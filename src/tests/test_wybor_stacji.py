import pytest

from monitor_powietrza.model import Stacja
from monitor_powietrza.wybor_stacji import aktywne_id, dodaj, filtruj, usun
from monitor_powietrza.wyjatki import BladListyStacji, BrakDanychPomiarowych


def test_dodaj_kolejnosc():
    domyslne = [1, 2, 3, 4]
    dodatkowe = [5]
    dostepne = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}
    wynik = dodaj(dodatkowe, [5, 6, 1, 6], dostepne, domyslne=domyslne)
    assert wynik == [5, 6]
    assert dodatkowe == [5] 
    assert aktywne_id(wynik, domyslne=domyslne) == [1, 2, 3, 4, 5, 6]
    with pytest.raises(BrakDanychPomiarowych):
        dodaj(dodatkowe, [999], dostepne, domyslne=domyslne)
    with pytest.raises(BladListyStacji):
        dodaj(dodatkowe, [6, 7, 8, 9], dostepne, domyslne=domyslne)
    assert dodatkowe == [5] 
def test_usun_dodatkowa():
    domyslne = [1, 2, 3, 4]
    dodatkowe = [5, 6]
    po_usunieciu = usun(dodatkowe, 5, domyslne=domyslne)
    assert po_usunieciu == [6]
    assert dodatkowe == [5, 6]
    assert usun(po_usunieciu, 5, domyslne=domyslne) == [6]
    with pytest.raises(BladListyStacji):
        usun(dodatkowe, 2, domyslne=domyslne)


def test_filtruj_diakrytyka():
    stacje = [
        Stacja(id=1, nazwa="Kraków, Al. Krasińskiego", miasto="Kraków"),
        Stacja(id=2, nazwa="Łódź, ul. Gdańska", miasto="Łódź"),
        Stacja(id=3, nazwa="Lublin, ul. Obywatelska", miasto="Lublin"),
    ]
    assert filtruj(stacje, "") == stacje
    assert filtruj(stacje, "   ") == stacje
    assert [s.id for s in filtruj(stacje, "krakow")] == [1]
    assert [s.id for s in filtruj(stacje, "LODZ")] == [2]
