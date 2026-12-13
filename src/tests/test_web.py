from datetime import datetime

import pytest

from monitor_powietrza.cache import Cache
from monitor_powietrza.model import Pomiar, Stacja, Stanowisko
from monitor_powietrza.serwis import STACJE, Serwis, Wynik
from monitor_powietrza.web import create_app
from monitor_powietrza.wyjatki import (
    BladOdpowiedziApi,
    BladSieci,
    BrakDanychPomiarowych,
)


class FakeKlient:
    def pobierz_stacje(self) -> list[Stacja]:
        return [Stacja(id=st_id, nazwa=f'Stacja {st_id}', miasto='Lublin') for st_id in STACJE]
    
    def pobierz_stanowiska(self, stacja_id: int) -> list[Stanowisko]:
        return [Stanowisko(id=stacja_id * 10, parametr='PM10', jednostka='µg/m³')]

    def pobierz_pomiary(self, stanowisko_id: int) -> list[Pomiar]:
        return [Pomiar(stanowisko_id, datetime(2026, 12, 1, 10, 0), 32.4), Pomiar(stanowisko_id, datetime(2026, 12, 1, 11, 0), None)]

class FakeSerwis:
    def __init__(self, zepsute_stanowisko_id: int | None = None, nieaktualne: bool = False, blad_sieci: bool = False):
        self.zepsute_stanowisko_id = zepsute_stanowisko_id
        self.nieaktualne = nieaktualne
        self.blad_sieci = blad_sieci

        self._stacje: dict[int, Stacja] = {}
        for idx, sid in enumerate(STACJE, start=1):
            self._stacje[sid] = Stacja(
                id=sid,
                nazwa=f"Stacja Testowa {idx}",
                miasto=f"Miasto {idx}",
                stanowiska=[
                    Stanowisko(id=sid * 10 + 1, parametr="PM10", jednostka="µg/m³"),
                    Stanowisko(id=sid * 10 + 2, parametr="NO2", jednostka="µg/m³"),
                ],
            )
        for extra_id in range(101, 107):
            self._stacje[extra_id] = Stacja(
                id=extra_id,
                nazwa=f"Stacja Dodatkowa {extra_id}",
                miasto=f"Miasto {extra_id}",
                stanowiska=[
                    Stanowisko(id=extra_id * 10 + 1, parametr="PM10", jednostka="µg/m³"),
                    Stanowisko(id=extra_id * 10 + 2, parametr="NO2", jednostka="µg/m³"),
                ],
            )


        self.dane_pomiarowe: list[Pomiar] = [
            Pomiar(stanowisko_id=STACJE[0] * 10 + 1, czas=datetime(2026, 12, 2, 12, 0), wartosc=40.0),
            Pomiar(stanowisko_id=STACJE[0] * 10 + 1, czas=datetime(2026, 12, 2, 13, 0), wartosc=65.0),
            Pomiar(stanowisko_id=STACJE[0] * 10 + 1, czas=datetime(2026, 12, 2, 14, 0), wartosc=120.0),
        ]

    def stacja(self, stacja_id: int) -> Wynik[Stacja]:
        if stacja_id not in self._stacje:
            raise BrakDanychPomiarowych(f'{stacja_id} nie ma w liście stacji ({STACJE})!')
        if self.blad_sieci:
            raise BladSieci('Błąd sieci!')
        return Wynik(dane=self._stacje[stacja_id], nieaktualne=self.nieaktualne)

    def pomiary(self, stacja_id: int, stanowisko_id: int) -> Wynik[list[Pomiar]]:
        if self.zepsute_stanowisko_id is not None and stanowisko_id == self.zepsute_stanowisko_id:
            raise BladOdpowiedziApi("400 Bad Request")
        pomiary = [
            Pomiar(stanowisko_id=stanowisko_id, czas=p.czas, wartosc=p.wartosc)
            for p in self.dane_pomiarowe
        ]
        return Wynik(dane=pomiary, nieaktualne=self.nieaktualne)

    def pomiary_parametru(self, stacja_id: int, parametr: str) -> Wynik[list[Pomiar]]:
        stacja = self._stacje[stacja_id]
        stanowisko = next((s for s in stacja.stanowiska if s.parametr == parametr), None)
        if stanowisko is None:
            return Wynik(dane=[], nieaktualne=self.nieaktualne)
        return self.pomiary(stacja_id, stanowisko.id)

    def stacje(self) -> Wynik[list[Stacja]]:
        if self.blad_sieci:
            raise BladSieci("Błąd sieci!")
        return Wynik(dane=list(self._stacje.values()), nieaktualne=self.nieaktualne)


@pytest.fixture
def cache(tmp_path):
    c = Cache(f"sqlite:///{tmp_path / 'test.db'}")
    yield c
    c.zamknij()

@pytest.fixture
def client():
    fs = FakeSerwis()
    app = create_app(serwis=fs, secret_key="test-secret")
    app.config['TESTING'] = True
    return app.test_client()

def test_strona_glowna(cache):
    serwis = Serwis(cache, klient=FakeKlient())
    app = create_app(serwis)
    client = app.test_client()
    resp = client.get('/')
    html = resp.get_data(as_text=True)

    assert resp.status_code == 200
    assert "Stacja 12096" in html
    assert "PM10" in html
    assert "32.4" in html
    assert 'nieaktualne' not in html
    assert 'Źródło danych: Główny Inspektorat Ochrony Środowiska (GIOŚ)' in html

def test_index_dane(client):
    resp = client.get('/')
    assert resp.status_code == 200

    html = resp.data.decode('utf-8')
    assert 'Stacja Testowa' in html
    assert 'PM10' in html
    assert '120.0' in html
    assert 'Powyżej poziomu odniesienia' in html

def test_stacja_szczegoly(client):
    sid = STACJE[0]
    resp = client.get(f'/stacja/{sid}')
    assert resp.status_code == 200

    resp1 = client.get(f'/stacja/{sid}?parametr=PM10')
    html = resp1.data.decode('utf-8')
    assert resp1.status_code == 200
    assert "Statystyki dla PM10" in html
    assert 'Ostatnie pomiary' in html

def test_porownanie(client):
    resp = client.get('/porownanie')
    assert resp.status_code == 200

    resp1 = client.get(f'/porownanie?parametr=PM10&stacje={STACJE[0]}')
    assert resp1.status_code == 200
    html = resp1.data.decode('utf-8')
    assert 'Stacja Testowa 1' in html

def test_wykres_stacja(client):
    resp = client.get(f'/wykres/stacja/{STACJE[0]}/PM10.png')
    assert resp.status_code == 200
    assert resp.mimetype == 'image/png'
    assert resp.data.startswith(b'\x89PNG\r\n\x1a\n')

def test_wykres_porownanie(client):
    resp = client.get(f'/wykres/porownanie/PM10.png?stacje={STACJE[0]}&stacje={STACJE[1]}')
    assert resp.status_code == 200
    assert resp.mimetype == 'image/png'
    assert resp.data.startswith(b'\x89PNG\r\n\x1a\n')

def test_obsluga_bledu_api():
    serwis = FakeSerwis(zepsute_stanowisko_id=STACJE[0] * 10 + 1)
    app = create_app(serwis=serwis)
    test_client = app.test_client()
    resp_index = test_client.get("/")
    html = resp_index.data.decode("utf-8")
    assert resp_index.status_code == 200
    assert 'Brak aktualnego pomiaru' in html

    resp_stacja = test_client.get(f"/stacja/{STACJE[0]}?parametr=PM10")
    html = resp_stacja.data.decode('utf-8')
    assert resp_stacja.status_code == 200
    assert 'Brak pomiarów dla wybranego parametru' in html

    resp_wykres = test_client.get(f"/wykres/stacja/{STACJE[0]}/PM10.png")
    assert resp_wykres.status_code == 200

def test_nieistniajaca_stacja():
    serwis = FakeSerwis(zepsute_stanowisko_id=STACJE[0] * 82 + 1)
    app = create_app(serwis=serwis)
    resp = app.test_client().get("/stacja/999999")
    assert resp.status_code == 404

def test_blad_api():
    serwis = FakeSerwis(blad_sieci=True)
    app = create_app(serwis=serwis)
    resp = app.test_client().get("/stacja/12096")
    assert resp.status_code == 503

def test_dodaj_stacje(client):
    resp = client.post("/stacje/dodaj", data={"stacje": ["105"]}, follow_redirects=True)
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "Dodano wybrane stacje." in html
    assert "Stacja Dodatkowa 105" in html

    html_porownanie = client.get("/porownanie").get_data(as_text=True)
    assert "Stacja Dodatkowa 105" in html_porownanie


def test_limit_stacji(client):
    resp = client.post("/stacje/dodaj", data={"stacje": ["101", "102", "103", "104", "105"]}, follow_redirects=True,)
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "Przekroczono maksymalną liczbę stacji" in html

    html_index = client.get("/").get_data(as_text=True)
    assert "Stacja Dodatkowa 105" not in html_index


def test_usun_stacje(client):
    resp_domyslna = client.post(f"/stacje/{STACJE[0]}/usun", follow_redirects=True)
    html_domyslna = resp_domyslna.get_data(as_text=True)
    assert "Nie można usunąć domyślnej stacji" in html_domyslna
    assert "Stacja Testowa 1" in html_domyslna

    client.post("/stacje/dodaj", data={"stacje": ["105"]}, follow_redirects=True)
    assert "Stacja Dodatkowa 105" in client.get("/").get_data(as_text=True)

    resp_usun = client.post("/stacje/105/usun", follow_redirects=True)
    html_po = resp_usun.get_data(as_text=True)
    assert "Usunięto stację z listy!" in html_po
    assert "Stacja Dodatkowa 105" not in html_po

