class BladMonitoraPowietrza(Exception):
    """Bazowy wyjątek aplikacji."""


class BladSieci(BladMonitoraPowietrza):
    """Wyjątek zgłaszany przy problemach z połączeniem sieciowym z API."""
    pass


class BladOdpowiedziApi(BladMonitoraPowietrza):
    """Wyjątek zgłaszany, gdy API zwróci błąd HTTP lub niepoprawny format danych."""
    pass


class BrakDanychPomiarowych(BladMonitoraPowietrza):
    """Wyjątek zgłaszany, gdy stacja lub stanowisko nie posiada danych pomiarowych."""
    pass


class BladCache(BladMonitoraPowietrza):
    """Wyjątek zgłaszany przy błędach odczytu lub zapisu w lokalnej bazie SQLite."""
    pass
