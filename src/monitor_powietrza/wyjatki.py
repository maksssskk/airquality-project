class BladMonitoraPowietrza(Exception):
    """Bazowy wyjątek aplikacji."""


class BladSieci(BladMonitoraPowietrza):
    """Wyjątek zgłaszany przy problemach z połączeniem sieciowym z API."""


class BladOdpowiedziApi(BladMonitoraPowietrza):
    """Wyjątek zgłaszany, gdy API zwróci błąd HTTP lub niepoprawny format danych."""


class BrakDanychPomiarowych(BladMonitoraPowietrza):
    """Wyjątek zgłaszany, gdy stacja lub stanowisko nie posiada danych pomiarowych."""


class BladCache(BladMonitoraPowietrza):
    """Wyjątek zgłaszany przy błędach odczytu lub zapisu w lokalnej bazie SQLite."""

class BladListyStacji(BladMonitoraPowietrza):
    """Wyjątek zgłaszany przy naruszeniu reguł listy stacji (np. limit lub próba usunięcia domyślnej)."""
