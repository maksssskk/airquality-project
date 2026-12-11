from pathlib import Path

from monitor_powietrza.cache import Cache
from monitor_powietrza.serwis import Serwis
from monitor_powietrza.web import create_app


def main() -> None:
    Path("dane").mkdir(exist_ok=True)
    cache = Cache("sqlite:///dane/cache.db")
    serwis = Serwis(cache)
    app = create_app(serwis)
    app.run(debug=True)


