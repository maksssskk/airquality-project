import os
import secrets
from pathlib import Path

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from monitor_powietrza.cache import Cache
from monitor_powietrza.model import Pomiar
from monitor_powietrza.przetwarzanie import NORMY, pomiary_na_df, statystyki_stanowisk
from monitor_powietrza.serwis import STACJE, Serwis
from monitor_powietrza.web.wykresy import wykres_czasowy, wykres_porownawczy
from monitor_powietrza.wybor_stacji import MAX_STACJI, aktywne_id, dodaj, filtruj, usun
from monitor_powietrza.wyjatki import (
    BladListyStacji,
    BladOdpowiedziApi,
    BladSieci,
    BrakDanychPomiarowych,
)


def create_app(serwis: Serwis | None = None, secret_key: str | None = None) -> Flask:
    """Główna funkcja tworzenia aplikacji na Flasku."""

    app = Flask(__name__)
    app.secret_key = secret_key or os.environ.get("MONITOR_SECRET_KEY") or secrets.token_hex(16)

    if serwis is None:
        Path("dane").mkdir(exist_ok=True)
        cache = Cache("sqlite:///dane/cache.db")
        serwis = Serwis(cache)

    app.config["SERWIS"] = serwis

    @app.errorhandler(BrakDanychPomiarowych)
    def blad_404(e):
        return "<h1>404 - Nie znaleziono danych</h1>", 404

    @app.errorhandler(BladSieci)
    @app.errorhandler(BladOdpowiedziApi)
    def blad_503(e):
        return "<h1>503 - Serwis GIOŚ jest chwilowo niedostępny</h1>", 503

    def _wczytaj_dodatkowe() -> list[int]:
        dane = session.get('dodatkowe_stacje', [])
        if isinstance(dane, list):
            for d in dane:
                if not isinstance(d, int) or isinstance(d, bool):
                    raise BladListyStacji(f'Dane({dane}) podano nieprawidłowo!')
            return dane
        else:
            raise BladListyStacji(f'Dane({dane}) podano nieprawidłowo!')

    def _zapisz_dodatkowe(stacje_id: list[int]) -> None:
        session['dodatkowe_stacje'] = list(stacje_id)

    @app.get('/')
    def index():
        """Tworzy stronę główną aplikacji."""

        serwis: Serwis = app.config['SERWIS']
        karty_stacji = []
        nieaktualne = False
        aktywne = aktywne_id(_wczytaj_dodatkowe())
        set(aktywne)
        for stacja_id in aktywne:
            odczyty = []
            try:
                res_stacja = serwis.stacja(stacja_id)
                stacja = res_stacja.dane
                nieaktualne = res_stacja.nieaktualne or nieaktualne
            except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                continue
            for s in stacja.stanowiska:
                if s.parametr not in NORMY:
                    continue
                try:
                    res_pomiar = serwis.pomiary(stacja_id, s.id)
                except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                    odczyty.append({
                        "parametr": s.parametr,
                        "jednostka": s.jednostka,
                        "wartosc": None,
                        "czas": None,
                        "przekroczona": False,
                    })
                    continue
                last_pomiar = next((p for p in reversed(res_pomiar.dane) if p.wartosc is not None), None)
                norma = NORMY.get(s.parametr)
                if norma is not None and last_pomiar is not None:
                    przekroczona = norma.przekroczona(last_pomiar.wartosc)
                else:
                    przekroczona = False

                nieaktualne = res_pomiar.nieaktualne or nieaktualne

                odczyty.append({
                    "parametr": s.parametr,
                    "jednostka": s.jednostka,
                    "wartosc": last_pomiar.wartosc if last_pomiar is not None else None,
                    "czas": last_pomiar.czas if last_pomiar is not None else None,
                    "przekroczona": przekroczona,
                })

            karty_stacji.append({"stacja": stacja, "odczyty": odczyty})

        return render_template('index.html', karty_stacji=karty_stacji, nieaktualne=nieaktualne, domyslne_id=set(STACJE), liczba_aktywnych=len(aktywne), max_stacji=MAX_STACJI)
    
    @app.get("/wykres/stacja/<int:stacja_id>/<parametr>.png")
    def wykres_stacji(stacja_id: int, parametr: str):
        """Tworzy wykresy dla pewnych stacji i parametrów."""
        srv: Serwis = app.config["SERWIS"]
        try:
            wynik = srv.pomiary_parametru(stacja_id, parametr)
            dane = wynik.dane
        except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
            dane = []
        norma = NORMY.get(parametr)
        png = wykres_czasowy(dane, parametr, norma=norma)
        return Response(png, mimetype="image/png")


    @app.get("/stacja/<int:stacja_id>")
    def stacja_szczegoly(stacja_id: int):
        """Tworzy stronę informacji dotyczącej pojedynczej stacji."""
        srv: Serwis = app.config["SERWIS"]
        wynik_st = srv.stacja(stacja_id)
        stacja = wynik_st.dane
        parametry = list(dict.fromkeys(s.parametr for s in stacja.stanowiska))
        wybrany_parametr = request.args.get('parametr')
        if wybrany_parametr not in parametry:
            if len(parametry) != 0:
                wybrany_parametr = parametry[0]
            else:
                wybrany_parametr = None
        statystyki = None
        pomiary = []
        nieaktualne = wynik_st.nieaktualne

        if wybrany_parametr is not None:
            try:
                wynik_pom = srv.pomiary_parametru(stacja_id, wybrany_parametr)
                nieaktualne = nieaktualne or wynik_pom.nieaktualne
                pomiary = list(reversed(wynik_pom.dane[-24:]))
                if wynik_pom.dane:
                    df = pomiary_na_df(wynik_pom.dane, stacja.stanowiska)
                    df_stat = statystyki_stanowisk(df)
                    if not df_stat.empty and df_stat.iloc[0]["liczba"] > 0:
                        statystyki = df_stat.iloc[0].to_dict()
                        statystyki["liczba"] = int(statystyki["liczba"])
            except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                pomiary = []
                statystyki = None
        return render_template('stacja.html', stacja=stacja, parametry=parametry, wybrany_parametr=wybrany_parametr, statystyki=statystyki, pomiary=pomiary, nieaktualne=nieaktualne)

    @app.get('/wykres/porownanie/<parametr>.png')
    def porownanie_parametr(parametr: str):
        """Tworzy wykres porównujący stacje dla wybranego parametru."""

        srv: Serwis = app.config["SERWIS"]
        serie: dict[str, list[Pomiar]] = {}
        aktywne = aktywne_id(_wczytaj_dodatkowe())
        aktywne_set = set(aktywne)
        ids = [sid for sid in request.args.getlist("stacje", type=int) if sid in aktywne_set]
        if not ids:
            ids = list(aktywne)
        for stacja_id in ids:
            wynik_stacja = srv.stacja(stacja_id)
            try:
                wynik_pom = srv.pomiary_parametru(stacja_id, parametr)
                etykieta = f"{wynik_stacja.dane.miasto} — {wynik_stacja.dane.nazwa}"
                serie[etykieta] = wynik_pom.dane
            except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                serie[wynik_stacja.dane.nazwa] = []
        png = wykres_porownawczy(serie=serie, parametr=parametr, norma=NORMY.get(parametr))
        return Response(png, mimetype='image/png')
    
    @app.get('/porownanie')
    def porownanie():
        """Tworzy porównanie wybranych stacji."""

        srv: Serwis = app.config["SERWIS"]
        wiersze = []
        nieaktualne = False
        aktywne = aktywne_id(_wczytaj_dodatkowe())
        aktywne_set = set(aktywne)
        wszystkie_stacje = []
        for sid in aktywne:
            try:
                wszystkie_stacje.append(srv.stacja(sid).dane)
            except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                continue

        wybrany_parametr = request.args.get('parametr')
        parametry = list(dict.fromkeys(s.parametr for st in wszystkie_stacje for s in st.stanowiska))
        wybrane_stacje = [sid for sid in request.args.getlist("stacje", type=int) if sid in aktywne_set]
        if len(wybrane_stacje) == 0:
            wybrane_stacje = list(aktywne)
        if not wybrane_stacje:
            wybrane_stacje = list(aktywne)
        if wybrany_parametr not in parametry:
            wybrany_parametr = parametry[0] if parametry else None
        mapa_stacji = {st.id: st for st in wszystkie_stacje}
        for s in wybrane_stacje:
            try:
                wynik_pom = srv.pomiary_parametru(s, wybrany_parametr)
                last_pomiar = next((p for p in reversed(wynik_pom.dane) if p.wartosc is not None), None)

                norma = NORMY.get(wybrany_parametr)
                if norma is not None and last_pomiar is not None:
                    przekroczona = norma.przekroczona(last_pomiar.wartosc)
                else:
                    przekroczona = False

                nieaktualne = wynik_pom.nieaktualne or nieaktualne
                
                wiersze.append({
                    "stacja": mapa_stacji[s],
                    "wartosc": last_pomiar.wartosc if last_pomiar is not None else None,
                    "czas": last_pomiar.czas if last_pomiar is not None else None,
                    "przekroczona": przekroczona,
                })

            except (BladSieci, BladOdpowiedziApi, BrakDanychPomiarowych):
                wiersze.append({
                    "stacja": mapa_stacji[s],
                    "wartosc": None,
                    "czas": None,
                    "przekroczona": False,
                })
        return render_template("porownanie.html", stacje=wszystkie_stacje, parametry=parametry, wybrany_parametr=wybrany_parametr, wybrane_stacje=wybrane_stacje, wiersze=wiersze, nieaktualne=nieaktualne)

    @app.get('/stacje/dodaj')
    def dodaj_form():
        """Dodaje nowe stacje z listy dostępnych na stronę i do wykresów."""
        srv: Serwis = app.config['SERWIS']
        wynik = srv.stacje()
        aktywne = aktywne_id(_wczytaj_dodatkowe())
        aktywne_set = set(aktywne)
        dostepne = [s for s in wynik.dane if s.id not in aktywne_set]
        zapytanie = request.args.get('q', '')
        filtr = filtruj(dostepne, zapytanie)

        limit_bez_zapytania = 30
        if zapytanie.strip():
            pokaz = filtr
        else:
            pokaz = filtr[:limit_bez_zapytania]

        return render_template('dodaj_stacje.html', stacje=pokaz, zapytanie=zapytanie, liczba_aktywnych=len(aktywne), max_stacji=MAX_STACJI, nieaktualne=wynik.nieaktualne, liczba_wszystkich=len(filtr))


    @app.post('/stacje/dodaj')
    def dodaj_post():
        srv: Serwis = app.config['SERWIS']
        wybrane = request.form.getlist('stacje', type=int)
        if not wybrane:
            flash('Nie wybrano zadnych stacji.', 'error')
            return redirect(url_for('dodaj_form'))
        else:
            try:
                dostepne_id = {s.id for s in srv.stacje().dane}
                nowe_dodatkowe = dodaj(_wczytaj_dodatkowe(), wybrane, dostepne_id)
                _zapisz_dodatkowe(nowe_dodatkowe)
                flash("Dodano wybrane stacje.", "success")
                return redirect('/')

            except (BladListyStacji, BrakDanychPomiarowych, BladSieci, BladOdpowiedziApi) as e:
                flash(str(e), 'error')
                return redirect('/stacje/dodaj')

    @app.post('/stacje/<int:stacja_id>/usun')
    def usun_post(stacja_id):
        try:
            nowe_dodatkowe = usun(_wczytaj_dodatkowe(), stacja_id)
            _zapisz_dodatkowe(nowe_dodatkowe)
            flash('Usunięto stację z listy!', 'success')
        except BladListyStacji as e:
            flash(str(e), 'error')
        return redirect('/')
    return app
        


