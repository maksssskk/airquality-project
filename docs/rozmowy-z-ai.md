# Zapis rozmów z asystentem AI (Claude)

Ten plik pokazuje, jak korzystałem z asystenta AI (Claude) przy projekcie „Monitor jakości powietrza”. Najważniejsze są instrukcje, które dostawałem: opisują, co ma zrobić dany moduł, jakie decyzje trzeba podjąć i jakie testy napisać. Nie dostawałem gotowych modułów. W instrukcjach są tylko podpisy funkcji, krótkie fragmenty i wskazówki. Cały kod pisałem sam i wklejałem go do sprawdzenia.

---

## 1. Jak będziemy pracować? (17.11.2026)

**Maksym Kot:** Wszystkie zadania z laboratoriów już zrobiłem i chcę teraz zamknąć sprawę projektu. Planuję skończyć go do 17 grudnia. Wiem, że sam go nie zrobię, więc proszę Cię o pomoc. Nie potrzebuję od razu gotowego projektu (wybrałem temat 5.4). Mógłbyś opisywać, jak widzisz projekt (co ma być w klasach itd.), a ja sam będę pisał kod, a w razie błędów będę Ci go wklejał. Czy możemy się tak umówić, czy zaproponujesz coś lepszego? Na razie chcę dokończyć dwie klasy, których jeszcze nie zrobiłem. Powiedz, co jeszcze mi brakuje.

**Claude:** Zgodził się na taki podział pracy. On opisuje moduł (po co jest, jakie klasy lub funkcje, jak mają się zachowywać) i podaje listę testów. Ja piszę kod i testy i wklejam kod oraz wynik `uv run pytest`. Najpierw dostaję podpowiedzi, a poprawkę kodu pokazuje tylko wtedy, gdy utknę. Po każdym module krótko sprawdzamy, czy umiem wyjaśnić, dlaczego jest zrobiony w ten sposób.

Co jeszcze trzeba zrobić na zajęcia 8:

- **Klasa `Stanowisko` w `model.py`:** pola `id`, `parametr` (np. `"PM10"`), `jednostka`. Klasa niezmienna (`frozen=True`), tak jak `Pomiar`.
- **Klasa `Stacja` w `model.py`:** pola `id`, `nazwa`, `miasto` i lista stanowisk. Do listy potrzebne jest `field(default_factory=list)`. Bez tego wszystkie stacje dzieliłyby jedną listę. Klasa nie jest niezmienna, bo stacja jest uzupełniana stanowiskami. Metoda `dodaj_stanowisko(stanowisko)` i metoda, która szuka stanowiska po parametrze i rzuca `BrakDanychPomiarowych`, gdy go nie ma.
- **Testy:** z 3 do około 8–10. Znalezione stanowisko, wyjątek, `dodaj_stanowisko`, niezależne listy dwóch stacji, `Pomiar` z wartością `None`, niezmienność `Pomiar`.
- **Drobiazgi:** sprawdzić, czy w `__init__.py` jest funkcja `main` (do niej odwołuje się `pyproject.toml`), zaktualizować README, uruchomić `uv run pytest` i `uv run ruff check`, zrobić commit i push.

Przypomniał też: rozszerzenia trzeba zgłosić najpóźniej na zajęciach 12, a laboratorium 7 wysłać na platformę.

## 2. Klasy Stacja i Stanowisko oraz pierwsze testy (17.11.2026)

**Maksym Kot:** (kilka wiadomości w ciągu godziny) Zapytałem, czym jest klasa `Stanowisko`. Potem wklejałem kolejne wersje klas `Stacja` i `Stanowisko` oraz moje pierwsze testy. Przy testach napisałem, że nie rozumiem, co z czym mam porównywać.

**Claude:**

- Wyjaśnił, że stanowisko to pojedynczy czujnik na stacji, który mierzy jeden parametr, np. PM10. Stacja ma wiele stanowisk, a stanowisko ma wiele pomiarów. `Pomiar` ma `stanowisko_id`, a `Norma` ma `parametr`, więc przez stanowisko można powiązać pomiar z normą.
- Przy kolejnych wersjach wskazywał błędy:
  - zły import wyjątku (`from wyjatki import ...` zamiast importu z pakietu),
  - metoda zwracała napis zamiast obiektu `Stanowisko`,
  - zła adnotacja typu (`-> None` w metodzie, która coś zwraca),
  - `raise` wewnątrz pętli zamiast po pętli.
- Przy testach zauważył, że `assert s.stanowisko_dla('PM10')` sprawdza tylko, czy wynik „jest prawdziwy”, więc przeszedłby nawet przy błędnym kodzie. Wyjaśnił schemat testu: **przygotuj dane, wywołaj, porównaj z tym, co sam włożyłeś**. Użył porównania z kluczem w szufladzie: sprawdzamy, czy dostajemy dokładnie ten klucz, który tam położyliśmy.
- Pokazał szkielet testu z lukami do uzupełnienia (nie gotowy test):

```python
def test_stanowisko_dla():
    st = Stanowisko(...)                       # 1. przygotuj dane
    s = Stacja(..., [st])
    wynik = s.stanowisko_dla("PM10")           # 2. wywołaj
    assert wynik == ...                        # 3. porównaj z tym, co włożyłeś
```

- Przy teście wyjątku: przygotowanie danych ma być **poza** blokiem `with pytest.raises(...)`, a w środku tylko jedno wywołanie, które ma rzucić wyjątek.
- Przy teście `dodaj_stanowisko`: stacja ma być na początku pusta, inaczej test przechodzi także wtedy, gdy metoda nic nie robi. Przy teście niezależnych list potrzebne są dwie stacje bez listy w konstruktorze.
- Lista pozostałych testów: `Pomiar` z `None`, niezmienność `Pomiar` (`FrozenInstanceError`).
- Zachęcał do sprawdzania: „czy ten test by się wywalił, gdyby kod był zepsuty?”.

## 3. Na jakim jestem etapie i co dalej? (18.11.2026)

**Maksym Kot:** Wkleiłem `model.py` i testy. Chcę zacząć pisać projekt po trochu. Jaki jest plan dalej?

**Claude:** Potwierdził, że model i 9 testów wyglądają dobrze (trzeba je tylko uruchomić, sprawdzić `main` i README). Potem przedstawił plan na kolejne etapy:

1. **`klient_api.py`:** rozpoznanie API, `requests`, ponowienia, parsowanie JSON na obiekty z modelu, wyjątki `BladSieci` i `BladOdpowiedziApi`, testy z `monkeypatch`.
2. **`cache.py`:** modele SQLAlchemy, zapis do SQLite bez duplikatów, testy.
3. **`przetwarzanie.py`:** Pandas i NumPy, funkcje `DataFrame → DataFrame`, które nie zmieniają wejścia.
4. **Web (Flask):** wykresy, porównanie stacji, przekroczenia norm.
5. **Optymalizacja i finisz:** profilowanie, pokrycie testami, README.

Ostrzegł też o API GIOŚ. W internecie jest dużo starych przykładów z adresem `.../pjp-api/rest/...`. Sprawdził w sieci i znalazł informację, że GIOŚ zapowiedział wycofanie starych usług oraz że działa nowa wersja pod `api.gios.gov.pl/pjp-api/v1/`, w formacie JSON-LD. Nie wszystko mógł potwierdzić na oficjalnej stronie, więc poprosił, żebym sam obejrzał dokumentację (Swagger) i prawdziwe odpowiedzi.

## 4. Oficjalna dokumentacja API (18.11.2026)

**Maksym Kot:** Wkleiłem link do strony z dokumentacją API GIOŚ.

**Claude:** Otworzył stronę i potwierdził:

- stare usługi zostały wycofane 30.06.2025; aktualne adresy mają `/v1/` (np. `.../v1/rest/station/findAll`), są też linki do dokumentacji Open API (Swagger);
- format odpowiedzi to JSON-LD;
- limity zapytań są różne: bieżące dane (od ostatniej pełnej godziny do trzeciej doby wstecz) mają duży limit, a metadane i dane archiwalne tylko po kilka zapytań na minutę;
- bieżące dane są w czasie lokalnym, a wszystkie wartości w µg/m³;
- osoba wykorzystująca dane musi wyraźnie podać źródło, więc trzeba je pokazać w aplikacji;
- dane nie są na bieżąco weryfikowane i mogą się później zmienić.

Wniosek: limity uzasadniają cache w SQLite, a czas lokalny trzeba świadomie traktować w modelu.

## 5. Pierwsze odpowiedzi API (18.11.2026)

**Maksym Kot:** Wkleiłem trzy odpowiedzi API: listę stacji, listę stanowisk i pomiary.

**Claude:**

- Opisał, skąd brać pola:

| Odpowiedź | Klucz z listą | Pola, które bierzemy |
| --- | --- | --- |
| stacje | `"Lista stacji pomiarowych"` | `Identyfikator stacji`, `Nazwa stacji`, `Nazwa miasta` |
| stanowiska | `"Lista stanowisk pomiarowych dla podanej stacji"` | `Identyfikator stanowiska`, `Wskaźnik - kod` |
| pomiary | `"Lista danych pomiarowych"` | `Data`, `Wartość` |

- Zwrócił uwagę na rzeczy, które wpływają na model: współrzędne są napisami, `Ulica` bywa `null`, ścieżka klucza w `@context` różni się od klucza w danych. Odpowiedzi są stronicowane (trzeba patrzeć na `totalPages`, a nie na `next`).
- Postawił trzy pytania, na które miałem odpowiedzieć sam:
  1. Na jednej stacji są dwa stanowiska `PM10` (295 i 14397). Co ma zwracać wyszukiwanie po parametrze?
  2. W pomiarze jest tylko tekstowy „Kod stanowiska”, a `Pomiar.stanowisko_id` to liczba. Skąd ją wziąć?
  3. W odpowiedzi nie ma jednostki, a oficjalna strona mówi o µg/m³. Co zrobić z `Stanowisko.jednostka`?
- Polecił przygotować przycięte przykłady do testów i najpierw napisać czyste funkcje, bez sieci.

## 6. Moje decyzje (18.11.2026)

**Maksym Kot:** 1. Trzeba zwracać wszystkie stanowiska, bo pomiary mogą być różne. 2. Pole „kod stanowiska” z odpowiedzi API (tekst typu `DsCzerStraza-O3-1g`) trzeba jakoś zapisać automatycznie, np. osobne dla każdego regionu. (Chodziło mi o identyfikator w danych, a nie o kod programu.) 3. Niech zostaną te jednostki, które są. Opisz, co mam zrobić dalej.

**Claude:** Zgodził się z decyzją 1 (metoda zwraca listę). Przy decyzji 3 wyjaśnił, że jednostki nie przychodzą w odpowiedzi, więc `jednostka` będzie jedną stałą (µg/m³). Przy decyzji 2 wyjaśnił nieporozumienie: tekstowy „Kod stanowiska” (np. `DsCzerStraza-O3-1g`) można zignorować, a `stanowisko_id` znam z adresu zapytania, więc parser pomiarów ma dostać je jako argument i nic nie trzeba generować. Potem rozpisał kroki:

1. Zmienić `model.py`: metoda zwraca listę wszystkich dopasowań, a przy braku rzuca `BrakDanychPomiarowych`. Zaktualizować testy i dodać test na dwa `PM10`.
2. Zrobić przycięte przykłady w `tests/dane/` (m.in. rekord z `"Wartość": null`).
3. Napisać w `klient_api.py` trzy parsery (stacje, stanowiska, pomiary) bez sieci.
4. Napisać testy parserów: normalny przykład, `null`, zepsuty wejście (ma być `BladOdpowiedziApi`).

## 7. Ile kroków do dobrej oceny? (22.11.2026)

**Maksym Kot:** Ile kroków muszę zrobić według wymagań, żeby oddać projekt na jak najlepszą ocenę? I co jest w tych krokach?

**Claude:** Razem **12 kroków**, ułożonych z wymagań prowadzącego (poziom 5, temat 5.4).

*Fundament*
1. **Model i wyjątki:** `Stacja`, `Stanowisko`, `Pomiar`, `Norma` i własne wyjątki.
2. **Parsery odpowiedzi API:** czyste funkcje `dict → Stacja/Stanowisko/Pomiar` i testy na przyciętych przykładach w `tests/dane/` (w tym `null` i zepsute dane, które mają dać `BladOdpowiedziApi`).
3. **Klient HTTP:** `requests` z timeoutem, ponowieniami, obejściem stron po `totalPages` i zamianą błędów na `BladSieci`. Testy przez `monkeypatch`, bez sieci.

*Dane i logika*

4. **Cache SQLite przez SQLAlchemy:** tabele stacji, stanowisk i pomiarów, unikalność (stanowisko, czas), „dociągnij tylko brakujące”. Testy na SQLite.
5. **Warstwa logiki** między klientem a cache. Osobny moduł, żeby Flask nie chodził do API bezpośrednio. Tak spełniam wymóg kilku warstw (dane, logika, interfejs).
6. **Przetwarzanie w Pandas:** braki, wartości odstające, jednostki i czas, przekroczenia norm przez `Norma`. Funkcje `DataFrame → DataFrame` bez zmiany wejścia.

*Interfejs*

7. **Panel Flask:** wykresy czasowe, porównanie stacji, przekroczenia norm (Matplotlib), źródło GIOŚ w stopce. Testy przez `test_client`.

*Powyżej bazowej oceny*

8. **Zgłoszenie rozszerzeń** (najpóźniej na zajęciach 12).
9. **Realizacja rozszerzenia** z testami i opisem w README.

*Wymagania poziomu 5*

10. **Optymalizacja:** profilowanie (`cProfile`) najwolniejszego etapu, przyspieszenie i pomiar „przed i po” zapisany w README.
11. **Jakość i oddanie:** co najmniej 25 testów i pokrycie ≥ 70%, `ruff`, sprawdzenie „czystego klonu” (`uv sync` i `uv run` mają działać), pełne README.
12. **Prezentacja** na zajęciach 14: 10 minut i pytania.

Co decyduje o ocenie:

- baza 5 jest przyznawana, gdy wszystkie wymagania poziomu są spełnione;
- minus 0,5 lub zwrot do poprawy, gdy jest za mało testów albo projekt nie uruchamia się z `uv sync`;
- główna pułapka: jeśli nie umiem wyjaśnić własnego kodu, ocena nie jest wystawiana do czasu obrony;
- jedno nietrywialne, przetestowane rozszerzenie daje +0,5, dwa rozszerzenia +1; nietrywialne to nowa technika z kursu albo uogólnienie architektury, a do tego testy i opis w README; kosmetyka się nie liczy.

Co ustalić z prowadzącym: czy rozszerzenie ma sens, gdy projekt jest zrobiony na 5; jakie rozszerzenia przyjmie dla tematu 5.4 (dla poziomu 5 nie ma gotowej listy); jakie są daty zajęć 12 i 14. Orientacyjny harmonogram do 17 grudnia: kroki 1–3 do końca listopada, kroki 4–6 do początku grudnia, kroki 7–9 do połowy grudnia, a na końcu kroki 10–12.

## 8. Kroki 1–4 dokładniej (22.11.2026)

**Maksym Kot:** Czy mógłbyś trochę dokładniej rozpisać kroki 1–4 (zmiana modelu, przykłady testowe, parsery, testy parserów)?

**Claude:** (nie prosiłem o kod, tylko o dokładniejszą instrukcję; dostałem opis, podpisy funkcji i listę testów)

**Krok 1. `model.py` i testy**

Metoda szuka po parametrze i teraz zbiera **wszystkie** dopasowania, a nie zwraca pierwszego. Podpis: `stanowiska_dla(self, parametr: str) -> list[Stanowisko]`.

- Zbierz dopasowania do listy (można użyć list comprehension).
- Jeśli lista jest pusta, rzuć `BrakDanychPomiarowych` z tym samym komunikatem.
- W przeciwnym razie zwróć listę.

Zastanów się, czy zostawić starą nazwę `stanowisko_dla` jako alias. Propozycja: nie, zmień nazwę metody i zaktualizuj testy, bo metoda nie jest nigdzie indziej używana.

Zmiany w testach (`tests/test_model.py`):

1. `test_stanowisko_dla`: wywołanie nowej metody, oczekiwany wynik to teraz `[st]`, a nie `st`.
2. `test_brak_parametru`: tylko nowa nazwa metody.
3. Nowy test na dwa `PM10`. Przygotuj dwa `Stanowisko` o id 295 i 14397, oba `"PM10"`, oraz trzecie z `"NO2"`. Dodaj wszystkie trzy do stacji. Wywołanie dla `"PM10"` ma zwrócić dokładnie `[pm10_a, pm10_b]`, a `NO2` nie może się tam znaleźć.

Samokontrola: gdyby metoda zwracała tylko pierwsze dopasowanie, czy nowy test by się wywalił? Powinien. A gdyby zwracała za dużo (też `NO2`)? Też powinien.

**Krok 2. Przykładowe dane do testów**

Utwórz `tests/dane/` i trzy pliki: `stacje.json`, `stanowiska.json`, `pomiary.json`.

Jak przyciąć: skopiuj prawdziwe pliki i zostaw w listach kilka rekordów. Resztę struktury (`@context`, `meta`, `links`, `totalPages`) zostaw. `meta` można skrócić, parsery jej nie potrzebują.

- Stacje: 3 rekordy, jeden koniecznie z `"Ulica": null`.
- Stanowiska: 4 rekordy: `NO2` (291), oba `PM10` (295 i 14397) i `PM2.5` (32560).
- Pomiary: 4–5 rekordów. Najlepiej pobierz prawdziwe dane stanowiska 295 w Swaggerze (`getData/295`). Jeśli nie, weź przykład, który już masz. Parserowi to obojętne, bo `Kod stanowiska` ignorujemy.
- Rekord z `null`: w jednym rekordzie ustaw `"Wartość": null`. Nie widziałem tego w prawdziwych danych, więc to test ostrożnościowy. Umowa: jeśli klucz jest, a wartość to `null`, wynik to `None`; jeśli klucza w ogóle nie ma, wynik to `BladOdpowiedziApi`.

Dwie pułapki:

- Po ręcznej edycji JSON musi być poprawny (zbędny przecinek na końcu listy go psuje). Sprawdź, otwierając plik przez `json.load`.
- Na Windowsie czytaj pliki z `encoding="utf-8"`.

Jak testy dostają plik: napisz małą funkcję pomocniczą `wczytaj(nazwa)`, która buduje ścieżkę przez `Path(__file__).parent / "dane" / nazwa` i zwraca `dict`. Możesz zrobić z niej fixture pytest (opcjonalnie).

**Krok 3. `klient_api.py`: trzy parsery**

Plik `src/monitor_powietrza/klient_api.py`. Podpisy:

```python
def parsuj_stacje(dane: dict) -> list[Stacja]: ...
def parsuj_stanowiska(dane: dict) -> list[Stanowisko]: ...
def parsuj_pomiary(dane: dict, stanowisko_id: int) -> list[Pomiar]: ...
```

Skąd co się bierze (klucze z JSON):

| Parser | Klucz z listą | Pola |
| --- | --- | --- |
| stacje | `"Lista stacji pomiarowych"` | `Identyfikator stacji`, `Nazwa stacji`, `Nazwa miasta` |
| stanowiska | `"Lista stanowisk pomiarowych dla podanej stacji"` | `Identyfikator stanowiska`, `Wskaźnik - kod` |
| pomiary | `"Lista danych pomiarowych"` | `Data`, `Wartość` |

Wskazówki:

- Klucze z spacjami i polskimi literami wynieś do stałych na górze modułu. Jednostkę `"µg/m³"` też trzymaj w stałej i wstawiaj do `Stanowisko.jednostka`.
- Pamiętaj: klucz w `@context` różni się od klucza w danych, użyj tego z danych.
- Data: `datetime.strptime(napis, "%Y-%m-%d %H:%M:%S")`. Strefy czasowej nie ruszaj, zostaw komentarz, że czas jest lokalny, bez strefy.
- W JSON wartość `83` może być liczbą całkowitą. Zamień ją na `float`, ale tylko gdy nie jest `None`.
- `stanowisko_id` dla `Pomiar` pochodzi z **argumentu** funkcji, nie z odpowiedzi.
- Błędy: obejmij parsowanie tak, żeby `KeyError`, `ValueError` i `TypeError` zamieniały się w `BladOdpowiedziApi` z komunikatem, co jest nie tak. Sprawdź, jak zachować przyczynę błędu przez `raise ... from ...`. Zastanów się, czy łapać błąd dla każdego rekordu, czy dla całej funkcji, i co to zmienia w komunikacie.

**Krok 4. Testy parserów (`tests/test_klient_api.py`)**

Dla każdego parsera sprawdź (porównuj z **konkretnymi wartościami** z pliku):

- **Stacje:** liczba rekordów; pierwsza stacja ma oczekiwane `id`, `nazwa`, `miasto`; `stanowiska == []`.
- **Stanowiska:** oba `PM10` z id 295 i 14397; poprawne `parametr`-y; `jednostka` równa stałej.
- **Pomiary:** wszystkie `Pomiar` mają `stanowisko_id == 295` (wywołanie z 295); `czas` pierwszego rekordu to konkretna data; wartości typu `float`; kolejność jak w pliku.
- **`null`:** rekord z `"Wartość": null` daje `wartosc is None`.
- **Zepsute wejście:** `dane = {}`; lista bez jednego klucza (np. usunięte `"Data"`); zły format daty (`"abc"`). W każdym przypadku `pytest.raises(BladOdpowiedziApi)`. Można się dowiedzieć o `@pytest.mark.parametrize`, żeby nie kopiować testu.

Po tym kroku będzie około 17 testów z potrzebnych 25.

Kolejność: najpierw krok 1 (`uv run pytest` ma być zielony), potem pliki z przykładami, potem parser i testy, jeden parser po drugim.

## 9. Nowa metoda i testy (22.11.2026)

**Maksym Kot:** Wkleiłem nową wersję metody `stanowiska_dla` i testy.

**Claude:** Wskazał błędy w metodzie: zwracany jest wynik `res.append(s)` (czyli `None`), a `return` w pętli kończy funkcję przy pierwszym dopasowaniu. Powiedział, w jakiej kolejności ma to wyglądać: w pętli tylko dodawać dopasowania, po pętli sprawdzić, czy lista jest pusta (wtedy wyjątek), na końcu zwrócić listę. W testach: `test_dwa_pm10` niczego nie sprawdza (`assert s.stanowiska` jest zawsze prawdziwe po dodaniu stanowisk), stare testy wywołują starą nazwę metody, a w teście jest id `14937` zamiast `14397`. Dał dwa eksperymenty myślowe: czy test spadnie, gdy metoda zwraca tylko pierwsze dopasowanie, i czy spadnie, gdy zwraca też `NO2`.

## 10. Parsery, testy i instrukcje od Gemini (22.11.2026)

**Maksym Kot:** Pokazałem instrukcję od Gemini do testów parserów oraz swój kod (parsery i testy). Zapytałem, czy dobrze robię, że pracuję według takich instrukcji: kod piszę sam, czasem z podpowiedziami, czasem z instrukcją prawie podyktowaną. Napisałem, że nie mam w głowie całego pomysłu na projekt, tylko README. Zapytałem, co dalej.

**Claude:**

- Odpowiedział, że ten sposób pracy jest w porządku, jeśli kod piszę sam i rozumiem go. Pokazał jedną myśl, która porządkuje cały projekt: dane płyną przez warstwy **API GIOŚ → klient i parsery → cache SQLite → logika → Pandas → Flask**, a każdy krok dodaje jeden blok tego łańcucha. Zaproponował, żebym zapisał ten schemat w README.
- Parsery ocenił jako poprawne (poprawne klucze, `null` daje `None`, zły wejście daje `BladOdpowiedziApi` z zachowaniem przyczyny).
- W testach wskazał trzy słabości:
  1. `test_pytest_raises` wykonuje tylko pierwszą z trzech kontroli, bo trzy wywołania są w jednym bloku `with pytest.raises`. Po pierwszym wyjątku reszta się nie uruchamia. Trzeba rozdzielić testy (np. `@pytest.mark.parametrize`) i dodać `{}` dla `parsuj_stanowiska`.
  2. Zamiana liczby całkowitej na `float` nie jest testowana, bo wszystkie wartości w pliku mają kropkę. Trzeba ustawić jedną wartość jako liczbę całkowitą (`83`) i sprawdzić, że jest `83.0`.
  3. Test z polem `"Ulica": null` niczego nie dowodzi, bo parser tego pola w ogóle nie czyta.
- Dodał drobiazgi: osobne importy w osobnych liniach, sprawdzenie liczby rekordów i wartości pierwszego rekordu.
- Opisał następny krok: klient HTTP (`requests`, ponowienia, paginacja, testy z `monkeypatch`).

## 11. „Dlaczego 12 kroków, skoro schemat ma sześć bloków?” (22.11.2026)

**Maksym Kot:** Jak to 12 kroków? Przecież mój schemat to API → klient i parsery → cache SQLite → logika → Pandas → Flask. Dwa pierwsze bloki zrobiłem, prawda?

**Claude:** Wyjaśnił, że schemat pokazuje, jak płyną dane, a 12 kroków to plan prac, w którym są też kroki nie o kodzie. Pokazał zgodność: blok „klient i parsery” to kroki 1–3 (kroki 1 i 2 gotowe, klient HTTP jeszcze nie), cache to krok 4, logika krok 5, Pandas krok 6, Flask krok 7. Kroki 8–12 (rozszerzenie, profilowanie, jakość i README, prezentacja) leżą poza schematem, ale tam jest ocena. Wniosek: pierwszy blok nie jest jeszcze zamknięty, bo parsery są, a klienta, który naprawdę wysyła zapytania, jeszcze nie.

## 12. Instrukcja: klient HTTP (22.11.2026)

**Maksym Kot:** Dobrze, to napisz mi tak samo, jak poprzednio, instrukcję do kroku 3.

**Claude:** (dostałem opis i podpisy funkcji, bez gotowej implementacji)

Krok 3 z planu 12 kroków (klient HTTP). Numeracja kroków tutaj jest własna, od 1 do 6. Cały kod piszesz Ty. Ja daję strukturę, podpowiedzi i listę sprawdzeń.

**Krok 1. Popraw testy parserów**

Zrób to najpierw (z poprzedniej wiadomości), zanim zaczniesz nową pracę:

- Rozbij `test_pytest_raises` tak, żeby każda kontrola się wykonywała, i dodaj `{}` dla `parsuj_stanowiska`.
- W `pomiary.json` ustaw jedną wartość jako liczbę całkowitą (`"Wartość": 83`) i sprawdź, że wynik to `83.0`.
- Rozdziel `import pytest, json, datetime` na osobne linie.
- Uruchom `uv run pytest` i `uv run ruff check`, potem commit.

**Krok 2. Stałe i funkcja niskiego poziomu `_pobierz`**

Na górze `klient_api.py` dodaj stałe: bazowy URL `https://api.gios.gov.pl/pjp-api/v1/rest`, timeout w sekundach, liczbę prób, pauzę między próbami i rozmiar strony. Maksymalny `size` sprawdź w Swaggerze.

Podpis:

```python
def _pobierz(sciezka: str, params: dict | None = None) -> dict: ...
```

Co robi funkcja:

1. Wywołuje `requests.get(BAZOWY_URL + sciezka, params=params, timeout=...)`.
2. Jeśli zapytanie nie udało się przez problem z połączeniem (timeout, brak połączenia) albo przyszła odpowiedź 5xx, czeka chwilę (`time.sleep`) i próbuje ponownie. Po ostatniej nieudanej próbie rzuca `BladSieci` z `raise ... from e`.
3. Jeśli odpowiedź to 4xx, ponawianie nie ma sensu. Co wtedy rzucić i dlaczego, decydujesz Ty. Zapisz tę decyzję w docstringu.
4. Zamienia treść na `dict` przez `response.json()`. Jeśli to nie JSON albo najwyższy poziom nie jest słownikiem, rzuca `BladOdpowiedziApi`.

Pułapki:

- **Timeout jest obowiązkowy.** Bez `timeout=` zapytanie może wisieć w nieskończoność.
- **Kolejność `except`.** Sprawdź w dokumentacji `requests`, po jakich klasach dziedziczy `requests.exceptions.JSONDecodeError`. Jeśli `.json()` jest w tym samym `try`, który łapie błędy połączenia, zepsuty JSON można pomylić z błędem sieci i niepotrzebnie ponawiać. Zastanów się, jak to rozdzielić.
- **Nie rób pauzy po ostatniej próbie.** Nie ma sensu czekać przed oddaniem błędu.
- **Nie ustawiaj `params={}` jako wartości domyślnej.** Dlatego w podpisie jest `None`.
- Pauzę można zwiększać z każdą próbą (opcjonalnie).

**Krok 3. Obejście stron `_pobierz_wszystkie`**

```python
def _pobierz_wszystkie(sciezka: str, klucz_listy: str) -> dict: ...
```

Logika:

- Pierwsza strona: `params={"page": 0, "size": ROZMIAR}`. Z odpowiedzi czytasz `totalPages`.
- Potem pobierasz strony od 1 do `totalPages - 1` i zbierasz elementy z `dane[klucz_listy]`.
- Zwracasz **jeden połączony słownik** `{klucz_listy: [wszystkie elementy]}`. Wtedy parsery z poprzedniego kroku zostają bez zmian.

Decyzje i pułapki:

- Kieruj się `totalPages`, a nie `links["next"]`: na ostatniej stronie `next` wskazuje nieistniejącą stronę.
- Jeśli nie ma `totalPages`, rzuć `BladOdpowiedziApi`.
- Pętla `for ... in range(...)` jest bezpieczniejsza niż `while`: nie może się zapętlić.
- Każda strona to osobne zapytanie. Na niektórych punktach końcowych limit to tylko 2 zapytania na minutę, więc nie rób stron mniejszych, niż trzeba.

**Krok 4. Trzy funkcje publiczne**

```python
def pobierz_stacje() -> list[Stacja]: ...
def pobierz_stanowiska(stacja_id: int) -> list[Stanowisko]: ...
def pobierz_pomiary(stanowisko_id: int) -> list[Pomiar]: ...
```

Każda ma dwie linie: wywołanie `_pobierz_wszystkie` i odpowiedni parser. Ścieżki: `/station/findAll`, `/station/sensors/{stacja_id}`, `/data/getData/{stanowisko_id}`. Klucze list już masz jako stałe.

Co z pustym wynikiem (stacja bez stanowisk): na razie nie decyduj. Klient po prostu zwraca pustą listę, a decyzję podejmiemy w warstwie logiki.

**Krok 5. Testy bez sieci (`tests/test_klient_http.py`)**

W testach nie wywołuj prawdziwego API. Podmieniaj `requests.get` przez `monkeypatch`.

Przygotowanie:

- Klasa udająca odpowiedź, z polem `status_code` i metodą `json()` (zwraca przygotowany słownik albo rzuca błąd dla zepsutego JSON).
- Funkcja udająca `get(url, params=None, timeout=None)`, która zapisuje każde wywołanie na liście i zwraca (albo rzuca) kolejny element ze scenariusza. Scenariusz to lista: odpowiedź albo obiekt wyjątku.
- Podmiana: `monkeypatch.setattr("monitor_powietrza.klient_api.requests.get", falszywy_get)`.
- `time.sleep` podmień na pustą funkcję, inaczej testy będą wolne.
- Funkcję pomocniczą `wczytaj_json` przenieś do `tests/conftest.py` albo zrób z niej fixture, żeby jej nie powielać.

Co sprawdzić:

1. Udane zapytanie zwraca słownik, a w wywołaniu są podane i URL, i `timeout`.
2. Dwie porażki i sukces: wynik zwrócony, trzy wywołania.
3. Wszystkie próby nieudane: `BladSieci`, liczba wywołań równa liczbie prób.
4. Odpowiedź 5xx: ponowienie, a po wyczerpaniu prób `BladSieci`.
5. Odpowiedź 4xx: dokładnie **jedno** wywołanie i wyjątek, który wybrałeś.
6. Zepsuty JSON: `BladOdpowiedziApi` i **jedno** wywołanie (bez ponawiania).
7. Paginacja z trzech stron (po 2 elementy): w wyniku 6 elementów, 3 wywołania, wartości `page` to 0, 1, 2.
8. Odpowiedź bez `totalPages`: `BladOdpowiedziApi`.
9. `pobierz_stacje()` z podmienioną odpowiedzią z `stacje.json`: zwraca listę `Stacja`.

Samokontrola: jeśli usuniesz `timeout=` z wywołania, czy któryś test spadnie? A jeśli usuniesz pauzę między próbami? A jeśli ustawisz `.json()` w złym `try`? Test 6 powinien spaść.

**Krok 6. Jedno ręczne uruchomienie na prawdziwym API**

Gdy wszystkie testy są zielone, sprawdź raz na żywym API: `pobierz_stacje()` (powinna przyjść lista rzędu kilkuset stacji), `pobierz_stanowiska(12096)` dla stacji z przykładu i `pobierz_pomiary(...)` dla id stanowiska z poprzedniego kroku. Uruchamiaj po jednym razie, nie w pętli (limity zapytań). Jeśli prawdziwa odpowiedź różni się od przykładów (inny klucz, `null` tam, gdzie nie spodziewałeś się), parser rzuci `BladOdpowiedziApi`. Wyślij mi komunikat błędu, to cenne znalezisko.

**Kolejność i co mi wysyłać**

1. Krok 1 (poprawione testy), `uv run pytest` zielony, commit.
2. Kroki 2 i 5 (testy 1–6): `_pobierz` razem z testami.
3. Kroki 3 i 5 (testy 7–8): obejście stron.
4. Kroki 4 i 5 (test 9): funkcje publiczne.
5. Krok 6, `uv run ruff check`, `uv run pytest --cov=monitor_powietrza` i commit.

Po tym będzie około 25 testów, a blok „API → klient i parsery” zamknięty. Kod przysyłam po częściach: najpierw `_pobierz` z testami 1–6.

## 13. Klient HTTP: ocena kodu (23.11.2026)

**Maksym Kot:** Wkleiłem klienta API i testy. To wszystko, co zrobiłem.

**Claude:**

- Pochwalił: `_pobierz` poprawnie rozróżnia 4xx (bez ponawiania) i 5xx (z ponawianiem), `.json()` jest poza pierwszym `try` (zepsuty JSON nie jest uznany za błąd sieci), pauza nie jest po ostatniej próbie, `_pobierz_wszystkie` kieruje się `totalPages` i sprawdza typy, a testy używają dobrze zrobionej sztucznej odpowiedzi i scenariusza.
- Błąd: `pobierz_pomiary` wywołuje `_pobierz` zamiast `_pobierz_wszystkie`, więc pobiera tylko pierwszą stronę (około 20 pomiarów zamiast kilku dni danych). Trzeba użyć obejścia stron i dodać test.
- Braki w testach: brak testów dla `pobierz_stanowiska` i `pobierz_pomiary`; pauzy podmieniane są pustą funkcją, więc usunięcie pauzy nie zepsułoby żadnego testu (trzeba zapisywać wywołania); nie wszystkie gałęzie sprawdzania w `_pobierz_wszystkie` są pokryte (można użyć `parametrize`).
- Drobne: `== True` w sztucznej odpowiedzi (ruff E712), import z innego pliku testowego zamiast `conftest.py`, jedno `uv run ruff format`.
- Dwa pytania do sprawdzenia na prawdziwym API: czy serwer przyjmuje `size=500` oraz co dzieje się przy przekroczeniu limitu zapytań (kod 429 jest teraz traktowany jak 4xx, bez ponawiania).
- Zalecił: poprawki, raport pokrycia (`--cov-report=term-missing`), jedno uruchomienie na prawdziwym API i dopiero potem cache.

## 14. Instrukcja: cache SQLite (23.11.2026)

**Maksym Kot:** Czy mógłbyś tak samo napisać następny krok po poprawkach?

**Claude:** (dostałem opis tabel, metod, decyzji i testów, bez gotowej implementacji)

Krok 4 z 12 (cache SQLite). Numeracja tu własna, od 1 do 7. Zaczynaj, gdy poprawki z poprzedniej wiadomości są zrobione, `pytest` jest zielony i raz uruchomiłeś klienta na prawdziwym API. Kod piszesz Ty.

**Czym jest „cache” tutaj.** API daje tylko ostatnie ~3 doby. Cache ma dwa zadania: (1) zachować stacje, stanowiska i pomiary między uruchomieniami, żeby Pandas i Flask pracowały na zebranej historii, (2) nie chodzić do API bez potrzeby. O tym, **kiedy** odświeżać, zdecyduje warstwa logiki (następny krok). Cache tylko przechowuje dane i **czas ostatniego pobrania**.

**Krok 1. Przygotowanie**

- Dodaj `*.db` do `.gitignore`: plik bazy nie może trafić do repozytorium.
- Pomyśl, czy dodać wyjątek `BladCache(BladMonitoraPowietrza)` w `wyjatki.py` dla błędów bazy (wtedy też wejdzie do README). To Twoja decyzja.
- Utwórz `src/monitor_powietrza/cache.py` i `tests/test_cache.py`.

**Krok 2. Modele ORM**

Użyj stylu SQLAlchemy 2.x (`DeclarativeBase`, `Mapped`, `mapped_column`). Twoje `Stacja`, `Stanowisko` i `Pomiar` to niezmienne `dataclass`-y z `model.py`. **Trzymaj klasy ORM osobno** (np. `StacjaORM`) i napisz dwie małe funkcje konwersji: z obiektu modelu na ORM i odwrotnie. Wtedy model domeny nie wie o bazie.

Tabele:

- **stacje:** `id` (klucz główny **z API**, nie autoinkrement), `nazwa`, `miasto`.
- **stanowiska:** `id` (z API), klucz obcy do stacji, `parametr`, `jednostka`.
- **pomiary:** `stanowisko_id`, `czas`, `wartosc` (może być `NULL`).
- **pobrania:** dla każdego klucza (np. id stanowiska albo nazwa „stacje”) czas ostatniego pobrania.

Decyzja o kluczu tabeli pomiary: klucz złożony (`stanowisko_id`, `czas`) albo własne `id` plus `UniqueConstraint` na tych dwóch polach. Klucz złożony jest prostszy. W obu przypadkach unikalność jest obowiązkowa, bo na niej opiera się ochrona przed duplikatami.

Czas: zapisujesz `czas` tak jak w modelu (lokalny, bez strefy). Dodaj komentarz.

**Krok 3. Klasa `Cache`**

Bazę podawaj przez parametr, żeby w testach można było podstawić tymczasowy plik:

```python
class Cache:
    def __init__(self, url: str = "sqlite:///monitor.db"): ...
```

W konstruktorze utwórz `engine` i tabele (`create_all`). Każdą operację wykonuj w krótkiej, własnej sesji (`with Session(engine) as s:` i transakcja), nie trzymaj jednej sesji przez cały czas.

Metody publiczne (nazwy wymyśl sam, podpisy orientacyjne):

- `zapisz_stacje(stacje)` i `wczytaj_stacje()`.
- `zapisz_stanowiska(stacja_id, stanowiska)` i `wczytaj_stanowiska(stacja_id)`.
- `zapisz_pomiary(pomiary)` i `wczytaj_pomiary(stanowisko_id, od=None, do=None)`, posortowane po czasie.
- `oznacz_pobranie(klucz, czas)` i `ostatnie_pobranie(klucz) -> datetime | None`.

Decyzje:

- Czy `wczytaj_stacje()` zwraca stacje **razem ze stanowiskami** (przez `dodaj_stanowisko`), czy puste. Propozycja: razem, bo wtedy `Stacja` jest pełna, ale to dodatkowe zapytanie, więc rozważ.
- Pusta baza: metody zwracają pustą listę albo `None`, nie rzucają wyjątku. Decyzja, co to znaczy, należy do warstwy logiki.

**Krok 4. Upsert, a nie zwykłe dodawanie**

Strona GIOŚ mówi, że dane **nie są na bieżąco weryfikowane i mogą się później zmienić**. Dlatego jeśli pomiar o tym samym (`stanowisko`, `czas`) przyjdzie drugi raz, jego wartość trzeba **zaktualizować**, a nie odrzucić i nie zdublować.

Wskazówki:

- W dialekcie SQLite w SQLAlchemy jest `insert(...).on_conflict_do_update(...)`. Znajdź w dokumentacji, jakie przyjmuje parametry (`index_elements`, `set_`). Warunek: w tabeli musi być unikalny indeks albo klucz główny właśnie na tych polach.
- Alternatywa: `session.merge()` dla obiektów z kluczem głównym.
- Wszystkie zapisy jednego wywołania rób **w jednej transakcji**, a nie z commitem po każdym wierszu. To różnica rzędu razy w szybkości i wrócimy do niej przy profilowaniu.
- Ta sama idea dotyczy stacji i stanowisk: ponowny zapis nie tworzy duplikatów, tylko aktualizuje pola.

**Krok 5. Pułapki**

- **`:memory:` w testach.** Przy bazie w pamięci każde nowe połączenie może widzieć pustą bazę. Pewniej dawać testom plik w `tmp_path`.
- **Klucze obce w SQLite domyślnie nie są sprawdzane.** Żeby zapis stanowiska dla nieistniejącej stacji kończył się błędem, trzeba włączyć `PRAGMA foreign_keys=ON` przez zdarzenie na połączeniu (`event.listens_for(Engine, "connect")`). To opcjonalne, ale dobre.
- **`NULL` w `wartosc`** ma wracać jako `None`, nie znikać.
- **Konwersja typów.** Po `wczytaj_*` obiekty mają być zwykłymi `dataclass`-ami modelu, a nie obiektami ORM z otwartej sesji (inaczej dostaniesz `DetachedInstanceError`).

**Krok 6. Testy (`tests/test_cache.py`)**

Każdy test ma własny `Cache` na `tmp_path`. Sprawdź:

1. Pełny cykl dla stacji (zapis, odczyt, wynik równy oryginałowi).
2. Ponowny zapis stacji nie zwiększa liczby, a zmiana `nazwa` aktualizuje rekord.
3. Stanowiska: oba `PM10` (295 i 14397) zapisane i zwrócone dla **właściwej** stacji, obce nie wchodzą.
4. Pomiary: pełny cykl, `None` zostaje `None`, kolejność rośnie po czasie.
5. Duplikaty pomiarów: ten sam (`stanowisko`, `czas`) dwa razy daje jeden rekord; z nową wartością aktualizuje go.
6. Filtr `od`/`do` zwraca tylko pomiary z zakresu.
7. Izolacja: pomiary jednego stanowiska nie mieszają się z innym.
8. Trwałość między uruchomieniami: utwórz `Cache` na pliku, zapisz, utwórz **drugi** `Cache` na tym samym pliku i odczytaj. To sedno cache.
9. Czas pobrania: najpierw `None`, po `oznacz_pobranie` zwraca ten czas, kolejne wywołanie go nadpisuje.
10. Pusta baza: `wczytaj_*` zwracają pustą listę bez błędów.

Samokontrola: jeśli usuniesz unikalność na (`stanowisko_id`, `czas`), który test spadnie? Jeśli zamienisz upsert na zwykłe dodawanie? Jeśli zakomentujesz `commit`, czy test trwałości to wykryje? Powinien.

**Krok 7. Podsumowanie i commit**

`uv run ruff check`, `uv run pytest --cov=monitor_powietrza --cov-report=term-missing`. W README dodaj krótki rozdział o cache: gdzie leży plik bazy, jakie tabele, czym jest upsert i dlaczego. Commit.

**Kolejność:** (1) kroki 1–2: modele i konwersje, pierwszy test (pełny cykl stacji); (2) krok 3 dla stacji i stanowisk z testami 1–3; (3) pomiary z upsertem (krok 4) i testy 4–7, tu będzie najwięcej nowego; (4) czas pobrania, trwałość i pusta baza (testy 8–10); (5) krok 7. Orientacyjny czas: 4–6 godzin.

## 15. Cache: ocena kodu i poprawki (24–25.11.2026)

**Maksym Kot:** Wkleiłem kod `cache.py` i testy, a następnego dnia poprawioną wersję.

**Claude:**

- Za pierwszą wersję pochwalił: osobne modele ORM i funkcje konwersji, upsert, `PRAGMA foreign_keys`, testy na `tmp_path` i test trwałości.
- Błąd w testach: w `test_dublowanie_pomiarom` zmienna `p1` była przypisana dwa razy, więc pierwszy pomiar nigdy nie trafiał do cache i upsert nie był testowany (zwykłe dodawanie też by przeszło). `test_izolacja_stanowisk` porównywał tylko `res1 != res2`, co przechodzi także przy złym wyniku.
- Brakowało testów: klucze obce (zapis dla nieistniejącej stacji ma dać `BladCache`), ponowny zapis stacji nie usuwa jej stanowisk, puste listy, błąd konstruktora (zła ścieżka).
- Dodatkowo: dodać `order_by` w odczytach (kolejność bez `ORDER BY` nie jest gwarantowana), pamiętać o limicie liczby parametrów w jednym zapytaniu SQLite przy dużych paczkach (wykonanie ze listą słowników), opcjonalnie metoda `zamknij()` i usunięcie powtarzającego się `try/except`.
- Po poprawkach potwierdził, że wszystko wymienione zostało naprawione, a blok cache jest gotowy. Zostały drobiazgi: nieużywana funkcja konwersji, kolejność fixture w pliku.

## 16. Instrukcja: warstwa logiki (25.11.2026)

**Maksym Kot:** Czy mógłbyś napisać warstwę logiki od nowa jako instrukcję, tak jak to robisz?

**Claude:** (dostałem opis klasy, decyzje i listę testów, bez gotowej implementacji)

To krok 5 z 12 (warstwa logiki). Numeracja kroków tutaj jest własna, od 1 do 8. Kod piszesz Ty. Ja daję strukturę, decyzje i sprawdzenia.

**Po co ta warstwa.** Teraz są dwa osobne bloki: klient (chodzi do API) i cache (zapisuje dane). Warstwa logiki decyduje, **kiedy** brać dane z cache, a kiedy z API. Tylko do niej będzie się odwoływał Flask, a Flask nie zna ani `requests`, ani SQLAlchemy.

**Krok 1. Przygotowanie**

- Utwórz `src/monitor_powietrza/serwis.py` i `tests/test_serwis.py`.
- Klasę możesz nazwać `Serwis` (albo inaczej).
- Sztuczne klasy do testów (klient i zegar, patrz krok 7) umieść w `tests/conftest.py` albo na początku pliku testowego.

**Krok 2. Konstruktor i zależności**

Wszystko, co dotyka świata zewnętrznego, przekazuj przez parametry, żeby testy nie potrzebowały sieci ani `monkeypatch`:

- `cache` (obiekt `Cache`);
- `klient`: obiekt z metodami `pobierz_stacje`, `pobierz_stanowiska`, `pobierz_pomiary`. Domyślnie weź sam moduł `klient_api` (moduł też ma te funkcje jako atrybuty, więc pasuje bez zmian), a w testach podstaw sztuczną klasę;
- `zegar`: funkcja zwracająca aktualny czas. Domyślnie `datetime.now`, w testach własna, którą przestawiasz ręcznie;
- czasy życia danych (TTL) jako parametry z wartościami domyślnymi z stałych.

Jakie TTL: według metadanych API stacje i stanowiska zmieniają się rzadko (raz w roku), a pomiary co godzinę. Stacje i stanowiska można trzymać np. dobę, a pomiary godzinę. Wartości wybierz sam.

**Krok 3. Zasada świeżości (jedno miejsce w całym kodzie)**

Nie kopiuj tej samej logiki do trzech metod. Zrób **jedną prywatną metodę**, która przyjmuje: klucz, TTL, funkcję pobierającą z API i funkcję zapisującą do cache. Algorytm słowami:

1. Zapytaj `cache.ostatnie_pobranie(klucz)`.
2. Jeśli wpis jest i od pobrania minęło mniej niż TTL, dane są świeże. Nie ruszaj API.
3. W przeciwnym razie pobierz z API, zapisz do cache **i dopiero wtedy** oznacz czas pobrania.

Klucze dla `pobrania`: `"stacje"`, `f"stanowiska:{id}"`, `f"pomiary:{id}"`.

Granica TTL: co, jeśli minęło dokładnie tyle, ile wynosi TTL? Świeże czy przeterminowane? Wybierz i napisz na to test, żeby granica nie zależała od przypadku.

**Krok 4. Gdy API jest niedostępne**

Co zrobić przy `BladSieci` albo `BladOdpowiedziApi`:

- **Jest jakiś cache dla tego klucza:** zwróć go (nawet przeterminowany) i zapisz ostrzeżenie przez `logging`.
- **Nie ma cache:** rzuć wyjątek dalej, nie oddawaj niczego.

Wskazówka, jak sprawdzić, czy cache istnieje: pomyśl, co zwraca `ostatnie_pobranie`. Zapytanie zakończone sukcesem, które zwróciło pustą listę (stacja bez stanowisk), też powinno liczyć się jako „cache jest”. Dlatego patrz na wpis o pobraniu, a nie na to, czy lista jest niepusta.

Decyzja dla Ciebie: jak powiadomić wywołującego, że dane są przeterminowane. Opcje: (1) zwracać razem z danymi flagę „świeże czy nie” (mały `dataclass` z dwoma polami), wtedy Flask może pokazać żółty baner; (2) zwracać tylko dane, a przeterminowanie tylko logować. Wybierz jedną opcję i trzymaj się jej we wszystkich metodach. Nie łap `BladCache`: błąd bazy to inny problem i nie warto go maskować.

**Krok 5. Metody publiczne i kolejność**

Z powodu kluczy obcych najpierw muszą być stacje, potem stanowiska, potem pomiary. Proponowany zestaw:

- **`stacje()`:** odświeża według zasady świeżości, zwraca stacje z cache.
- **`stacja(stacja_id)`:** gwarantuje, że stacje i jej stanowiska są pobrane, zwraca pełną `Stacja` ze stanowiskami. Jeśli takiej stacji nie ma nawet po odświeżeniu, rzuć `BrakDanychPomiarowych` (już istnieje i pasuje).
- **`pomiary(stacja_id, stanowisko_id, od=None, do=None)`:** najpierw `stacja(stacja_id)`, potem sprawdza, czy stanowisko należy do stacji (inaczej `BrakDanychPomiarowych`), odświeża pomiary i zwraca `cache.wczytaj_pomiary(...)`.

Alternatywa dla ostatniego punktu: `pomiary` przyjmuje tylko `stanowisko_id`. Ale wtedy cache nie wie, czy stanowisko jest już zapisane, i zapis pomiarów zawiedzie na kluczu obcym. Zastanów się, dlaczego przekazanie `stacja_id` jest pewniejsze.

Dodatek z modelu: metoda `Stacja.stanowiska_dla(parametr)` zwraca wszystkie stanowiska jednego parametru (np. oba `PM10`). To idealne miejsce, żeby jej użyć: „wszystkie pomiary parametru na stacji”.

Które stacje śledzić: zrób listę id kilku stacji w konfiguracji (stała lub mały plik), żeby nie pobierać pomiarów dla kilkuset. Wybierz z różnych miast, żeby porównanie na wykresach miało sens.

**Krok 6. Pułapki**

- Godzina w API jest lokalna i bez strefy, więc `datetime.now()` bez strefy zgadza się z danymi. Nie mieszaj z UTC.
- Czas pobrania oznacz **po** udanym zapisie, nie przed zapytaniem i nie po nieudanym.
- Pusta odpowiedź to też sukces: jeśli API zwróciło pustą listę, czas pobrania i tak trzeba zapisać (inaczej będziesz męczyć API przy każdym wywołaniu).
- Łap tylko `BladSieci` i `BladOdpowiedziApi`, nie `Exception`.
- Historia się kumuluje: API daje tylko ~3 doby, a `pomiary` czyta z cache, gdzie się zbierają. Dlatego czytaj z cache, a nie z odpowiedzi API.
- Żadnych `print`. Komunikaty rób przez `logging`.

**Krok 7. Testy (`tests/test_serwis.py`)**

Przygotowanie:

- **Sztuczny klient:** klasa z trzema metodami o tych samych nazwach, która zapisuje każde wywołanie na liście i zwraca przygotowane dane, a w razie potrzeby (flaga) rzuca `BladSieci`.
- **Sztuczny zegar:** obiekt ze zmienną `teraz`, wywoływany jak funkcja. W teście przesuwasz czas przez `timedelta`.
- **Cache:** prawdziwy `Cache` na `tmp_path`.

Co sprawdzić:

1. Pusty cache: dane pobrane z API, zapisane, API wywołane **raz**.
2. Świeży cache: drugie wywołanie **nie** idzie do API.
3. Czas przesunięty ponad TTL: API wywołane ponownie.
4. Dokładnie na granicy TTL: zachowanie takie, jak zdecydowałeś w kroku 3.
5. API niedostępne, ale w cache są dane: zwrócone dane z cache, bez wyjątku (i flaga „przeterminowane”).
6. API niedostępne i brak cache: wyjątek dochodzi do wywołującego.
7. Po nieudanym pobraniu czas pobrania **się nie zmienił**.
8. Dwa odświeżenia z nakładającymi się pomiarami: w cache suma bez duplikatów.
9. Pusta odpowiedź API: czas pobrania zapisany, kolejne wywołanie nie idzie do API.
10. Stacja, której nie ma, i stanowisko, które nie należy do stacji: `BrakDanychPomiarowych`.

Samokontrola: jeśli usuniesz sprawdzanie świeżości, który test spadnie? Jeśli zapiszesz czas pobrania jeszcze przed zapytaniem do API? Jeśli przy błędzie API po cichu zwrócisz pustą listę zamiast cache? Każda taka awaria powinna zepsuć przynajmniej jeden test.

**Krok 8. Podsumowanie**

`uv run ruff check`, `uv run pytest --cov=monitor_powietrza --cov-report=term-missing`. Rozdział w README: jaka jest logika świeżości, jakie TTL, co się dzieje przy awarii API. Commit.

**Kolejność i czas:** (1) kroki 1–3 (konstruktor, zasada świeżości, metoda `stacje()`) i testy 1–4; (2) krok 4 (awaria API) i testy 5–7; (3) krok 5: `stacja` i `pomiary`, testy 8–10; (4) krok 8. Orientacyjnie 3–5 godzin.

## 17. Warstwa logiki: ocena i instrukcja dla Pandas (26.11.2026)

**Maksym Kot:** Wkleiłem `serwis.py` i `test_serwis.py`.

**Claude:**

- Pochwalił: zależności przekazywane w konstruktorze, sztuczny zegar, jedna prywatna metoda świeżości, klasa `Wynik` z flagą `nieaktualne`, czas pobrania zapisywany po udanym zapisie, „cache jest” sprawdzane po wpisie o pobraniu, testy granicy TTL i awarii API.
- Co poprawić: (1) martwa gałąź w `pomiary_parametru`, bo `stanowiska_dla` samo rzuca wyjątek przy braku wyników, a komunikat w gałęzi jest błędny; (2) zbędna praca: dla każdego stanowiska `pomiary` znowu woła `stacja()` i czyta z cache wszystkie stacje (do wspólnej części wyodrębnić prywatną metodę; zapisać to jako kandydata do profilowania); (3) kosmetyka (`TypeVar` razem z `class Wynik[T]`, brak docstringu przy zwracanym `bool`); (4) sprawdzić na prawdziwym API, czy wybrane stacje mają `PM10`.
- Brakujące testy: `test_blad_zwraca_nieaktualne` powinien sprawdzać też zwrócone dane; nieznany parametr; awaria API dla pomiarów; osobny TTL pomiarów (po 30 minutach bez wywołania, po 61 z wywołaniem); przekazanie `od` i `do` do cache.

Potem dał instrukcję do następnego kroku:

**Krok 6 z 12: przetwarzanie danych w Pandas.** Numeracja tutaj jest własna, od 1 do 7. Plik `przetwarzanie.py`. Moduł jest **czysty**: przyjmuje listy z `model.py` i nic nie wie o `Serwis`, cache ani Flasku. Funkcje przyjmują `DataFrame` i zwracają nowy, wejścia nie zmieniają (jak w laboratorium 7).

**Krok 1. Zamiana na tabelę**

- `pomiary_na_df(pomiary, stanowiska)` z kolumnami, które sam ustalisz w docstringu (np. `stanowisko_id`, `czas`, `wartosc`, `parametr`, `jednostka`).
- `None` ma stać się `NaN`; `czas` ma mieć typ daty, `wartosc` typ `float`.
- Puste wejście też zwraca tabelę z poprawnymi kolumnami i typami. To typowa pułapka.
- Dodanie `parametr` robi się przez `merge`; znajdź w dokumentacji argument `validate`, który wyłapuje nieoczekiwane duplikaty.

**Krok 2. Czyszczenie**

- Duplikaty (`stanowisko_id`, `czas`): zostaw ostatni.
- Sortowanie po czasie.
- Luki: `resample("h")` w obrębie każdego stanowiska, żeby brakujące godziny stały się wierszami z `NaN` (w nowych wersjach pandas alias godziny pisze się małą literą).
- Wartości odstające: **oznacz**, nie usuwaj (kolumna logiczna). Metodę wybierasz sam (IQR, z-score, ruchoma mediana). Do percentyli przyda się NumPy.
- Wartości ujemne: sprawdź na prawdziwych danych, czy występują, zdecyduj, co to jest (błąd czujnika czy szum) i zapisz decyzję.
- Jednostki: API podaje wszystko w µg/m³ (nawet CO). Wymóg „ujednolicenie jednostek” spełnia się tu niemal automatycznie, ale można dodać małą funkcję przeliczania (np. CO w mg/m³) z testem.
- Pandas 3: pracuj przez `assign`, bez `df["x"] = ...` na parametrze i bez łańcuchowych przypisań, jak w laboratorium 7.

**Krok 3. Agregacje**

- Średnie dobowe dla każdego stanowiska. **Decyzja:** minimalny udział poprawnych godzin w dobie, przy którym średnią uznajemy (inaczej `NaN`). Ustal i przetestuj granicę.
- Średnia krocząca z 24 godzin (`rolling` z oknem jako napis, nie liczba).
- Statystyki na stanowisko (`groupby` z nazwanymi agregacjami): minimum, maksimum, średnia, liczba poprawnych.

**Krok 4. Przekroczenia norm**

- Najpierw zrób wersję naiwną przez `Norma.przekroczona` dla każdego wiersza.
- Potem wektorową: porównanie kolumny z kolumną limitów, dołączonych po parametrze. Wyniki mają być takie same, a szybkość można zmierzyć. To gotowy materiał do kroku 10 (profilowanie, przed/po).
- Decyzja: co robić z parametrem bez normy (ignorować czy oznaczać osobno). `NaN` nigdy nie przekracza. Wartość równa limitowi nie jest przekroczeniem, tak jak w `Norma`.
- **Normy.** Wybierz wartości z oficjalnego źródła i podaj je w README. Zmieniają się (na stronie GIOŚ jest wzmianka o wdrażaniu nowej dyrektywy europejskiej), więc nie bierz liczb z pamięci.

**Krok 5. Porównanie stacji**

- `pivot_table`: wiersze to czas (albo data), kolumny to stacje, wartości to średnia. W tabeli potrzebna jest do tego kolumna stacji (patrz krok 1).
- Decyzja: co robić, gdy na stacji są dwa stanowiska tego samego parametru (jak dwa `PM10`). Uśrednić, wybrać jedno czy pokazać osobno? Zapisz.

**Krok 6. Testy (na małych tabelach zbudowanych w teście).** Używaj `pandas.testing.assert_frame_equal` i `assert_series_equal`:

1. Zamiana: kolumny, typy, `None` staje się `NaN`.
2. Puste wejście daje tabelę z tymi samymi kolumnami.
3. Wejście nie zostało zmienione po wywołaniu.
4. Duplikaty usunięte, zostaje ostatni.
5. Luki to wiersze z `NaN`, godziny idą po kolei.
6. Wyraźny skok jest oznaczony jako odstający, zwykłe wartości nie, a oryginalna wartość zostaje.
7. Średnia dobowa: doba z dość dużą liczbą godzin daje liczbę, z mniejszą `NaN`, granica sprawdzona.
8. Przekroczenia: powyżej limitu tak, dokładnie na limicie nie, `NaN` nie, parametr bez normy według Twojej decyzji.
9. Wersja naiwna i wektorowa dają ten sam wynik.
10. Porównanie stacji: kształt i wartości tabeli przestawnej, z różnymi lukami.
11. Średnia krocząca na przykładzie policzonym ręcznie.

Jeśli `assert_frame_equal` narzeka na typ daty, może to być inna rozdzielczość czasu w pandas 3. Sprawdź rozdział „what's new” dla wersji 3.0 i twórz dane oczekiwane tym samym sposobem co wynik.

Samokontrola: jeśli zmienisz wejście w funkcji, który test spadnie? Jeśli liczysz `NaN` jak zero w średniej? Jeśli nie posortujesz przed `rolling`? Każda taka awaria powinna zepsuć przynajmniej jeden test.

**Krok 7. Podsumowanie.** `ruff`, pokrycie, rozdział w README (jakie kolumny, jakie decyzje o odstających i normach, dlaczego tak) i commit.

**Kolejność i czas:** (1) kroki 1–2 i testy 1–6; (2) krok 3 i testy 7 i 11; (3) kroki 4–5 i testy 8–10; (4) krok 7. Orientacyjnie 5–8 godzin. Kod przysyłaj po częściach, najpierw zamiana i czyszczenie z testami.

## 18. Pandas: ocena i instrukcja dla Flaska (29.11.2026)

**Maksym Kot:** Wkleiłem `przetwarzanie.py` i testy. Zmniejszyłem liczbę testów, bo nie wiem, jak zareaguje prowadzący na sto testów. Następne instrukcje pisz z kilkoma głównymi testami.

**Claude:**

- Uspokoił, że wymagane jest **minimum** 25 testów i pokrycie ≥ 70%, a górnej granicy nie ma. Obiecał, że następne instrukcje będą miały tylko kilka głównych testów.
- Ocena kodu: moduł jest dobry (funkcje zwracają nowe tabele, odstające są oznaczane, jest wersja naiwna i wektorowa przekroczeń). Najważniejszy problem: normy mają różne okresy uśredniania (np. dla PM10 to średnia dobowa), a funkcja porównuje wartości godzinowe. Poza tym: błąd z indeksami w `przekroczenia` po `merge` (użyć `map`), `int(24 * udzial)` zamiast `math.ceil`, kolejność „sortuj, potem usuń duplikaty”, przeliczanie CO przed sprawdzaniem norm, ostrzeżenie `All-NaN`, `numpy` brakujący w `pyproject.toml`. W testach: dublowanie nie rozróżnia „ostatni” od „pierwszy”, a osobny scenariusz CO powinien być osobnym testem.
- Potem dał instrukcję:

**Krok 7 z 12: panel Flask.** Numeracja tutaj jest własna, od 1 do 7. To „działający szkielet” na zajęcia 12.

**Krok 1. Struktura.** `src/monitor_powietrza/web/` z fabryką `create_app(serwis=None)` i folderami `templates/` oraz `static/`.

- Fabryka przyjmuje `Serwis`, dzięki temu testy podstawiają sztuczny.
- `main()` w `monitor_powietrza/__init__.py` (do niej odwołuje się skrypt w `pyproject.toml`) tworzy `Cache`, `Serwis`, aplikację i ją uruchamia. Sprawdź, czy ta funkcja istnieje.
- Wykresy wynieś do osobnego modułu (np. `web/wykresy.py`): czyste funkcje, które przyjmują dane i zwracają rysunek. Można je testować bez Flaska.

**Krok 2. Strony.**

- Główna `/`: lista stacji z listy `STACJE` i najświeższe wartości, oznaczenie przekroczeń.
- `/stacja/<id>`: wybór parametru i okresu (parametry zapytania), wykres szeregu czasowego, tabela statystyk.
- `/porownanie`: porównanie stacji dla jednego parametru.
- Baner „dane nieaktualne”, gdy `Wynik.nieaktualne` jest prawdziwe.
- Stopka ze źródłem danych (GIOŚ): to warunek korzystania z API.

**Krok 3. Wykresy.** Użyj obiektowego API Matplotlib (`matplotlib.figure.Figure`), a nie `pyplot`: `pyplot` trzyma stan globalny i źle znosi kilka zapytań naraz. Zapisz rysunek do `BytesIO` jako PNG i oddaj osobną trasą z typem `image/png` (albo wstaw na stronę). Linie dla kilku stanowisk tego samego parametru podpisz.

**Krok 4. Obsługa błędów.**

- `BrakDanychPomiarowych` daje stronę 404.
- `BladSieci` albo `BladOdpowiedziApi` bez cache daje zrozumiałą stronę 503, a nie ślad stosu.
- `BladCache` daje stronę 500 i wpis do dziennika.

**Krok 5. Pułapki.**

- Pierwsza wizyta z pustym cache może robić dużo zapytań do API i długo się ładować. Zastanów się, czy rozgrzewać cache przy starcie albo osobnym poleceniem, i sprawdź na prawdziwym API, czy nie trafiasz na limity. Jeśli tak, zmniejsz liczbę stacji albo parametrów na stronie głównej.
- Sprawdź, czy szablony trafiają do pakietu: sklonuj repozytorium od zera, zrób `uv sync` i `uv run monitor-powietrza`.
- Nie obliczaj w trasach: mają tylko wywoływać `Serwis`, `przetwarzanie` i szablon.

**Krok 6. Kilka głównych testów** (`app.test_client()`, sztuczny klient i zegar z `test_serwis`, które warto przenieść do `conftest.py`):

1. Strona główna: kod 200, na stronie nazwy stacji.
2. Strona stacji: 200, widoczny wybrany parametr; nieznane id daje 404.
3. Trasa wykresu zwraca `image/png`, a bajty zaczynają się sygnaturą PNG.
4. Nieaktualne dane: po awarii API przy istniejącym cache w odpowiedzi jest baner, a bez cache kod 503.
5. Stopka ze źródłem jest na stronie.

Samokontrola: jeśli usuniesz obsługę wyjątków, który test spadnie? Jeśli zapomnisz o typie odpowiedzi wykresu?

**Krok 7. Podsumowanie.** `ruff`, pokrycie (`--cov`), rozdział w README (jak uruchomić, zrzut ekranu), commit.

**Kolejność i czas:** (1) najpierw poprawki 1–2 z oceny i testy o duplikatach; (2) kroki 1–2 dla strony głównej i test 1; (3) wykresy i strona stacji (kroki 2–3), testy 2–3; (4) błędy i baner (krok 4), testy 4–5; (5) krok 7. Orientacyjnie 6–10 godzin. Kod przysyłaj po częściach: najpierw fabrykę aplikacji, `main()` i stronę główną z testem.

## 19. Warstwa Flask: ocena (2.12.2026)

**Maksym Kot:** Wkleiłem całą warstwę webową (fabrykę aplikacji, szablony, wykresy).

**Claude:**

- Pochwalił: fabrykę z wstrzykiwanym serwisem, wykresy przez `Figure` (bez `pyplot`), baner z nieaktualnymi danymi, stopkę ze źródłem, sprawdzanie wybranego parametru względem dostępnych.
- Poważniejsze uwagi: (1) trasy łapią tylko `BladOdpowiedziApi`, więc `BladSieci` i `BrakDanychPomiarowych` kończą się stroną 500 (potrzebne obsługi błędów 404 i 503, a wywołania `serwis.stacja(...)` trzeba objąć `try` dla każdej stacji osobno); (2) identyfikatory stacji z parametrów zapytania trzeba sprawdzać względem listy dozwolonych; (3) strona główna pokazuje wszystkie stanowiska stacji (w tym metale ciężkie), co wymusza wiele zapytań do API, więc powinna pokazywać tylko parametry z `NORMY`; (4) napis „PRZEKROCZENIE NORMY” jest mylący, bo porównuje wartość godzinową z normą, która dla PM10 dotyczy doby (lepiej: „poziom odniesienia” albo użyć średnich dobowych); (5) w `.gitignore` zapis `dane/` zignorowałby też `tests/dane/`, więc trzeba `/dane/`.
- Drobiazgi: karta stacji w `index.html` zamykała się przed listą pomiarów, literówki w interfejsie („Zródło”, „Srednia”, „Liczba wyswietlen”), statystyki liczone tylko dla pierwszego stanowiska. Opcjonalnie: zduplikowana logika „ostatni pomiar + przekroczenie” w dwóch trasach, `url_for` zamiast ścieżek w tekście.
- Dodał też, że nie widzi testów warstwy webowej, i przypomniał, które testy są główne.

## 20. Pomysły na rozszerzenie (2.12.2026)

**Maksym Kot:** Prowadzący powiedział, że jeśli wszystkie wymagania na 5 są spełnione, to dostanę 5 i rozszerzenie nie jest potrzebne. Ale jeśli wyjdzie 4,5, to rozszerzenie może zastąpić te 0,5. Zaproponuj, jakie jedno rozszerzenie mogę dodać.

**Claude:**

- Przypomniał kryteria z dokumentu: rozszerzenie jest nietrywialne, gdy wprowadza nową technikę z kursu (np. „API we Flasku”) albo uogólnia architekturę (nowe źródła jako klasy bez zmian w istniejącym kodzie), do tego ma testy i opis w README. Kosmetyka i „więcej wykresów” się nie liczą. Profilowanie nie jest rozszerzeniem, bo należy do wymagań tematu. Dla poziomu 5 nie ma gotowej listy, więc trzeba je uzgodnić z prowadzącym.
- Zaproponował cztery pomysły:
  1. **REST API (JSON) obok stron HTML:** najmniejsze ryzyko, korzysta z istniejących `Serwis` i `przetwarzanie`; około 4–6 godzin.
  2. **Prognoza kontra pomiary (drugie źródło danych przez klasę abstrakcyjną):** najbardziej efektowne, ale około 8–12 godzin i zależne od zewnętrznego API prognoz.
  3. **Wiersz poleceń i raporty (`argparse`, eksport):** około 4–6 godzin; rozwiązuje też wolne pierwsze ładowanie.
  4. **Trend liniowy w NumPy:** najszybszy, ale najsłabszy merytorycznie.
- Odradził mapę stacji (biblioteka spoza kursu), logowanie użytkowników (duży zakres) i dodatkowe wykresy (nie liczą się).
- Rekomendacja: REST API, jeśli celem jest zabezpieczenie przed −0,5 i brakuje czasu; prognoza kontra pomiary, jeśli jest zapas czasu. Rozszerzenie robić dopiero wtedy, gdy baza jest stabilna.

## 21. Prośba prowadzącego: lista stacji (11.12.2026)

**Maksym Kot:** (dwie wiadomości) Pokazałem projekt prowadzącemu. Bardzo mu się podobał, ale poprosił o dokumentację ważnych klas, README i możliwość zarządzania listą stacji. Założenia: cztery stacje domyślne (`STACJE`), dodawanie jednej lub kilku stacji z listy dostępnych stacji (lista z lokalnego JSON, wczytywanego przy starcie), maksymalnie 8 aktywnych stacji, w formularzu wyszukiwanie po mieście lub nazwie i pola wyboru, wybór zapisany w `session` (bez zmiany schematu SQLite), usuwanie dodanych stacji i szersza paleta kolorów dla 8 linii. Na razie bez CSS. Co o tym myślisz i jak to zrobić dobrze?

**Claude:** Zgodził się z pomysłem i ograniczeniami, ale zmienił trzy rzeczy:

1. **Lokalny JSON jest niepotrzebny.** Lista stacji jest już w cache (`serwis.stacje()` odświeża ją co 24 godziny), więc drugi plik byłby tylko starzejącą się kopią.
2. **Palety nie trzeba rozszerzać.** Standardowy cykl kolorów Matplotlib ma 10 kolorów. Problemem jest to, że linia poziomu odniesienia ma kolor niebieski jak pierwsza seria, a legenda z 8 długich nazw zasłania dane (wynieść legendę poza osie, skrócić podpisy).
3. **`session` jest dobra, ale z warunkami:** potrzebny `SECRET_KEY` (losowy klucz przy każdym starcie kasuje listę po restarcie, to trzeba opisać w README), a zmianę trzeba zapisywać przez przypisanie nowej wartości, nie przez zmianę listy w miejscu.

Zaproponował architekturę: osobny moduł z czystą logiką (bez Flaska) i nowy wyjątek, a Flask tylko czyta i zapisuje sesję i woła te funkcje. `STACJE` zostaje listą domyślnych, a w miejscach, gdzie jest białą listą, używa się aktywnych stacji. Trasy zmieniające stan to POST z przekierowaniem i komunikatem (`flash`). Wymienił kilka testów (dodawanie, usuwanie, filtr, trasy webowe) i pułapki: obciążenie API przy dodawaniu wielu stacji, walidacja danych z formularza po stronie serwera, brak ochrony CSRF (do opisania w README). Zaproponował kolejność prac: funkcjonalność, docstringi, wygląd, na końcu README. Przypomniał też o profilowaniu, które jest w wymaganiach poziomu 5, a nowe obciążenie da dobry materiał do pomiarów.

## 22. Instrukcja: zarządzanie listą stacji (11.12.2026)

**Maksym Kot:** Czy mógłbyś napisać instrukcję w takim stylu, jakie pisałeś wcześniej?

**Claude:** (dostałem opis kroków, podpisy funkcji i listę testów, bez gotowej implementacji)

To zarządzanie listą stacji. Numeracja kroków tutaj jest własna, od 1 do 9. Założenia: maksymalnie 8 stacji, `session`, bez zmiany schematu SQLite, bez CSS. Kod piszesz Ty.

**Krok 1. Przygotowanie**

- Zrób commit w obecnym stabilnym stanie i utwórz osobną gałąź (`git switch -c stacje-lista`). Jeśli coś pójdzie źle, `main` zostaje działający.
- Uruchom `uv run pytest`: przed startem wszystko ma być zielone.

**Krok 2. Wyjątek i czysta logika (bez Flaska)**

W `wyjatki.py` dodaj `BladListyStacji(BladMonitoraPowietrza)` na złamanie zasad listy (przekroczony limit, próba usunięcia stacji domyślnej). Dla nieznanego id użyj istniejącego `BrakDanychPomiarowych`. Dodaj oba do listy wyjątków w README.

Nowy moduł `wybor_stacji.py`, który nic nie wie o Flasku:

```python
MAX_STACJI = 8

def aktywne_id(dodatkowe: list[int], domyslne: list[int] = STACJE) -> list[int]: ...
def dodaj(dodatkowe: list[int], nowe: list[int], dostepne_id: set[int], domyslne=STACJE) -> list[int]: ...
def usun(dodatkowe: list[int], stacja_id: int, domyslne=STACJE) -> list[int]: ...
def filtruj(stacje: list[Stacja], zapytanie: str) -> list[Stacja]: ...
```

Zachowanie:

- **`aktywne_id`:** najpierw domyślne, potem dodatkowe, bez powtórzeń, z zachowaniem kolejności.
- **`dodaj`:** zwraca **nową** listę, wejściowych nie zmienia. Id, których nie ma w `dostepne_id`, dają `BrakDanychPomiarowych`. Już aktywne i duplikaty w `nowe` są po cichu pomijane. Jeśli po dodaniu aktywnych byłoby więcej niż `MAX_STACJI`, rzuć `BladListyStacji` i **niczego nie zmieniaj** (wszystko albo nic).
- **`usun`:** stacji domyślnej usunąć nie można (`BladListyStacji`). Jeśli id nie ma w dodatkowych, zwróć listę bez zmian (powtórne usunięcie to nie błąd).
- **`filtruj`:** pusty zapytanie zwraca wszystkie, w przeciwnym razie dopasowanie w `nazwa` albo `miasto`, bez rozróżniania wielkości liter i znaków diakrytycznych. Wskazówka: `unicodedata.normalize("NFKD", ...)` usuwa większość znaków diakrytycznych, ale „ł” się nie rozkłada, więc potrzebna jest osobna zamiana (`str.translate`). Wtedy „krakow” znajdzie „Kraków”.

**Krok 3. Testy logiki (zaraz po kroku 2)**

1. `dodaj`: domyślne pierwsze, duplikat pominięty, nieznane id daje `BrakDanychPomiarowych`, przekroczenie limitu daje `BladListyStacji`, a lista wejściowa po wywołaniu jest niezmieniona.
2. `usun`: dodaną można, domyślnej nie, powtórne usunięcie niczego nie psuje.
3. `filtruj`: „krakow” znajduje „Kraków”, a puste zapytanie zwraca wszystkie.

Samokontrola: jeśli `dodaj` zmienia listę wejściową, który test spadnie? Jeśli sprawdzenie limitu postawisz po częściowym dodaniu?

**Krok 4. `session` i `SECRET_KEY`**

W `create_app` dodaj parametr dla klucza: bierz go ze zmiennej środowiskowej, a gdy jej nie ma, wygeneruj losowy przez `secrets.token_hex()`. Losowy klucz kasuje sesje po restarcie i to jest w porządku dla projektu edukacyjnego, jeśli zapisane w README. W testach podawaj stały klucz.

Dwie funkcje pomocnicze w warstwie webowej:

- odczyt: `session.get("dodatkowe_stacje", [])` ze sprawdzeniem, że w środku są liczby całkowite;
- zapis: zawsze **przypisuj nową wartość** (`session["dodatkowe_stacje"] = nowa_lista`), nie zmieniaj listy w miejscu. Zmiana w miejscu nie oznacza sesji jako zmienionej i cookie się nie zaktualizuje. Dobry test na to jest w kroku 8.

Decyzja: czy cookie ma żyć po zamknięciu przeglądarki (`session.permanent = True` razem z czasem ważności), czy wystarczy zwykłe.

**Krok 5. Trasy**

Każda tylko wywołuje `wybor_stacji` i `serwis`, żadnych zasad w środku.

- **`GET /stacje/dodaj?q=…`:** bierze `serwis.stacje()` (cache, nie nowe pobranie), odrzuca już aktywne, stosuje `filtruj`, pokazuje pola wyboru, licznik „aktywne X/8” i baner, jeśli `nieaktualne`. Z około 290 stacji pokaż np. pierwsze 100 i wskazówkę, żeby zawęzić wyszukiwanie.
- **`POST /stacje/dodaj`:** `request.form.getlist("stacje", type=int)`. Nic nie wybrano: komunikat i powrót. W przeciwnym razie `dodaj`, zapis do sesji, `flash` o sukcesie. Błędy (`BladListyStacji`, `BrakDanychPomiarowych`) dają `flash` o błędzie bez zmiany listy. Zawsze kończ przekierowaniem (`redirect`), żeby odświeżenie strony nie powtarzało POST.
- **`POST /stacje/<int:stacja_id>/usun`:** to samo z `usun`.
- Pokazywanie komunikatów: w `base.html` wypisz `get_flashed_messages(with_categories=true)`. Dodaj w nawigacji link „Dodaj stację”.

**Krok 6. Aktywne stacje zamiast `STACJE`**

- `index`, `porownanie` i trasa wykresu porównania biorą `aktywne_id(...)` z sesji zamiast stałej.
- W `index.html` przy **dodanej** stacji mały formularz POST „Usuń”, przy domyślnych go nie ma (przekaż do szablonu zbiór id domyślnych). Serwer i tak odrzuca usunięcie domyślnej.
- W `porownanie` pola wyboru tylko dla aktywnych stacji, a wybrane id filtruj względem aktywnych.
- `/stacja/<id>` i `wykres_stacji` zostaw: `Serwis.stacja` sama rzuca `BrakDanychPomiarowych`, gdy stacji nie ma w spisie.
- `STACJE` zostaje listą domyślnych. Można zmienić nazwę na `STACJE_DOMYSLNE`, wtedy zaktualizuj importy.

**Krok 7. Wykres porównania dla 8 linii**

- Nie trzeba rozszerzać palety: standardowy cykl Matplotlib ma 10 kolorów.
- Linię poziomu odniesienia ustaw na szarą albo czarną przerywaną, bo teraz jest niebieska, jak pierwsza seria.
- Legendę wynieś pod wykres (parametry `bbox_to_anchor` i `ncol`). Zapisujesz z `bbox_inches="tight"`, więc legenda poza osiami też trafi na obrazek. Może być potrzebny wyższy rysunek.
- Podpis serii: krótsza nazwa (np. miasto i ulica), inaczej legenda z 8 długich nazw zaśmieci ekran.

**Krok 8. Testy warstwy webowej i ręczne sprawdzenie**

Rozszerz sztucznego klienta o kilka stacji ze stanowiskami (np. 10) i użyj jednego `test_client`, bo cookie zachowują się między zapytaniami. Dla komunikatów dodaj `follow_redirects=True`.

1. POST dodaje stację: pojawia się na `/` i w `/porownanie`.
2. POST ponad limit niczego nie zmienia, w odpowiedzi jest komunikat o błędzie.
3. Usunięcie domyślnej jest odrzucone, usunięcie dodanej działa, a po tym stacji nie ma na `/`.

Samokontrola: jeśli w zapisie sesji zrobisz `append` w miejscu, który test spadnie? (To sprawdza pułapkę z kroku 4.)

Ręczne sprawdzenie w przeglądarce:

- dodaj naraz 4 stacje i oceń, jak długo trwa następne otwarcie strony głównej;
- zrestartuj aplikację: co z wyborem (zależy od Twojej decyzji o kluczu)?
- wyczyść cookie: mają wrócić cztery domyślne.

**Krok 9. Podsumowanie**

- Docstringi dla nowych funkcji i dla kluczowych klas (`Stacja`, `Stanowisko`, `Pomiar`, `Norma`, `Cache`, `Serwis`, `Wynik`): pisz *dlaczego*, a nie tylko co.
- `uv run ruff check`, `uv run pytest --cov=monitor_powietrza --cov-report=term-missing`.
- Rozdział w README o zarządzaniu listą (limit 8, `session`, `SECRET_KEY`, brak ochrony CSRF jako znane ograniczenie).
- Commit w gałęzi, potem scalenie do `main`.

Pułapki:

- **Obciążenie API.** Każda nowa stacja przy następnej wizycie ściąga stanowiska i pomiary dla parametrów z `NORMY`. Istniejący `try/except` w `index` pokaże kartę bez danych, ale pierwsza wizyta z 8 stacjami może być wolna. To gotowy materiał do profilowania (czas z pustym i z ciepłym cache).
- **Stacje ze starej sesji.** Jeśli stacja zniknęła ze spisu, `index` ją po prostu pominie. Można też czyścić takie id.
- **CSRF** nie realizujemy, tylko opisujemy w README.

**Kolejność i czas:** (1) kroki 1–3: logika, wyjątek, testy (≈ 2 h); (2) krok 4 i trasa formularza z POST (≈ 2 h); (3) usuwanie, podstawienie aktywnych stacji, szablony (≈ 2 h); (4) krok 7 i testy warstwy webowej (≈ 1,5 h); (5) krok 9. Razem 6–9 godzin. Kod przesyłaj po częściach: najpierw wyjątek, `wybor_stacji.py` i trzy testy logiki.

## 23. Czy 100 stacji na liście to za dużo? (12.12.2026)

**Maksym Kot:** Zrobiłem wszystko, poprawki zrobię później. Pokazuję 100 pierwszych przefiltrowanych stacji. Czy to nie za dużo?

**Claude:** Odpowiedział, że technicznie to nie problem (lista pochodzi z cache, strona jest lekka), ale dla użytkownika ważne jest, jak wygląda obcięcie listy. Doradził: posortować po mieście i nazwie (inaczej to przypadkowa część stacji), pokazać widoczną informację „Pokazano X z Y” i pokazywać wszystkie wyniki, gdy jest aktywne wyszukiwanie (obcinać tylko przy pustym zapytaniu). Opcjonalnie: mniejszy limit bez zapytania albo lista województw (wymagałaby przeprowadzenia nowego pola przez parser, model, cache i testy). Dodał, że wybór nie zapisuje się między kolejnymi wyszukiwaniami (każde wyszukiwanie to nowe zapytanie GET), więc stacje najlepiej dodawać partiami.

