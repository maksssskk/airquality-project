import unicodedata

from monitor_powietrza.model import Stacja
from monitor_powietrza.serwis import STACJE
from monitor_powietrza.wyjatki import BladListyStacji, BrakDanychPomiarowych

MAX_STACJI = 8

_MAPA_POLSKICH_ZNAKOW = str.maketrans({"ł": "l", "Ł": "L"})


def _normalizuj(tekst: str) -> str:
    """Usuwa znaki diakrytyczne oraz ujednolica wielkość liter do wyszukiwania."""
    bez_l = tekst.translate(_MAPA_POLSKICH_ZNAKOW)
    rozlozony = unicodedata.normalize("NFKD", bez_l)
    bez_akcentow = "".join(zn for zn in rozlozony if not unicodedata.combining(zn))
    return bez_akcentow.casefold().strip()


def aktywne_id(dodatkowe: list[int], domyslne: list[int] = STACJE) -> list[int]:
    """Zwraca uporządkowaną listę aktywnych identyfikatorów stacji bez duplikatów."""
    wynik: list[int] = []
    widziane: set[int] = set()
    for stacja_id in [*domyslne, *dodatkowe]:
        if stacja_id not in widziane:
            wynik.append(stacja_id)
            widziane.add(stacja_id)
    return wynik


def dodaj(dodatkowe: list[int], nowe: list[int], dostepne_id: set[int], domyslne: list[int] = STACJE) -> list[int]:
    """Dodaje nowe stacje do listy dodatkowych, pilnując limitu oraz poprawności identyfikatorów."""
    for stacja_id in nowe:
        if stacja_id not in dostepne_id:
            raise BrakDanychPomiarowych(f"Nieznana stacja o id: {stacja_id}")

    obecne = set(aktywne_id(dodatkowe, domyslne))
    nowe_dodatkowe = list(dodatkowe)

    for stacja_id in nowe:
        if stacja_id not in obecne:
            nowe_dodatkowe.append(stacja_id)
            obecne.add(stacja_id)

    if len(aktywne_id(nowe_dodatkowe, domyslne)) > MAX_STACJI:
        raise BladListyStacji(f"Przekroczono maksymalną liczbę stacji ({MAX_STACJI}).")
    return nowe_dodatkowe


def usun(dodatkowe: list[int], stacja_id: int, domyslne: list[int] = STACJE) -> list[int]:
    """Usuwa wskazaną stację z listy dodatkowych, blokując usunięcie stacji domyślnych."""
    if stacja_id in domyslne:
        raise BladListyStacji("Nie można usunąć domyślnej stacji pomiarowej.")
    return [sid for sid in dodatkowe if sid != stacja_id]


def filtruj(stacje: list[Stacja], zapytanie: str) -> list[Stacja]:
    """Filtruje i sortuje listę stacji po mieście oraz nazwie bez względu na wielkość liter i polskie znaki."""
    fraza = _normalizuj(zapytanie)
    pasujace = (stacje if not fraza else [st for st in stacje if fraza in _normalizuj(st.nazwa) or fraza in _normalizuj(st.miasto)])
    return sorted(pasujace, key=lambda st: (_normalizuj(st.miasto), _normalizuj(st.nazwa)))

