from datetime import datetime

import pandas as pd

from monitor_powietrza.klient_api import JEDNOSTKA
from monitor_powietrza.model import Pomiar, Stacja, Stanowisko
from monitor_powietrza.przetwarzanie import (
    NORMY,
    pomiary_na_df,
    porownaj_stacje,
    przekroczenia,
    przekroczenie_naiwne,
    przelicz_co_mg,
    srednia_kroczaca,
    srednie_dobowe,
    statystyki_stanowisk,
    wyczysc_pomiary,
)


def test_pomiary_stanowiska():
    df = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), -0.5),
            Pomiar(12096, datetime(2026, 11, 19, 12, 0), None),
            Pomiar(12096, datetime(2026, 11, 20, 9, 0), -4.2),
        ],
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(10956, "PM2.5", JEDNOSTKA)],
    )

    assert df["wartosc"].dtype == "float64"
    assert pd.isna(df["wartosc"].iloc[1])
    assert isinstance(df["czas"].iloc[0], pd.Timestamp)


def test_puste_pomiary():
    df2 = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), -0.5),
            Pomiar(12096, datetime(2026, 11, 19, 1, 0), None),
            Pomiar(12096, datetime(2026, 11, 20, 9, 0), -4.2),
        ],
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(10956, "PM2.5", JEDNOSTKA)],
    )
    df = pomiary_na_df([], [])
    assert df.empty
    assert list(df.columns) == [
        "stanowisko_id",
        "czas",
        "wartosc",
        "parametr",
        "jednostka",
    ]
    assert list(df.dtypes) == list(df2.dtypes)


def test_wyczycz_dane():
    df = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), -0.5),
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), None),
            Pomiar(12096, datetime(2026, 11, 18, 14, 0), 4.2),
        ],
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(10956, "PM2.5", JEDNOSTKA)],
    )
    df_c = df.copy()
    res = wyczysc_pomiary(df)
    pd.testing.assert_frame_equal(df, df_c)
    assert datetime(2026, 11, 18, 11, 0) in list(res["czas"]) and datetime(
        2026, 11, 18, 12, 0
    ) in list(res["czas"])

    mask = res["czas"].dt.hour.isin([11, 12])
    assert res.loc[mask, "wartosc"].isna().all()
    assert pd.isna(res["wartosc"].iloc[0])


def test_wyczycz_odstajace():
    df = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), 15.0),
            Pomiar(12096, datetime(2026, 11, 18, 11, 0), 5000.0),
            Pomiar(12096, datetime(2026, 11, 18, 12, 0), 14.2),
            Pomiar(12096, datetime(2026, 11, 18, 13, 0), 18.4),
            Pomiar(12096, datetime(2026, 11, 18, 14, 0), 16.7),
            Pomiar(10956, datetime(2026, 11, 18, 15, 0), 16.7),
        ],
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(10956, "PM2.5", JEDNOSTKA)],
    )
    res = wyczysc_pomiary(df)
    assert list(res["czy_odstajacy"]) == [False, False, True, False, False, False]

    df = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 18, 10, 0), 0.5),
            Pomiar(12096, datetime(2026, 11, 18, 13, 0), 5000.0),
            Pomiar(12096, datetime(2026, 11, 18, 14, 0), 4.2),
        ],
        [Stanowisko(12096, "CO", JEDNOSTKA), Stanowisko(10956, "PM10", JEDNOSTKA)],
    )
    res2 = przelicz_co_mg(df)
    mask = res2["parametr"] == "CO"
    assert (res2.loc[mask, "jednostka"] == "mg/m³").all()
    assert list(res2.loc[mask, "wartosc"] * 1000) == list(df.loc[mask, "wartosc"])


def test_statystyki_agregacje():
    pomiary = (
        [Pomiar(12096, datetime(2026, 11, 28, h, 0), 20.0) for h in range(18)]
        + [Pomiar(12096, datetime(2026, 11, 29, h, 0), 40.0) for h in range(17)]
        + [
            Pomiar(10956, datetime(2026, 11, 28, 10, 0), 10.0),
            Pomiar(10956, datetime(2026, 11, 28, 11, 0), 30.0),
        ]
    )
    df = pomiary_na_df(
        pomiary,
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(10956, "PM2.5", JEDNOSTKA)],
    )

    sd = srednie_dobowe(df)
    sd_pm10 = sd[sd["stanowisko_id"] == 12096]
    assert sd_pm10["srednia"].iloc[0] == 20.0
    assert pd.isna(sd_pm10["srednia"].iloc[1])

    sk = srednia_kroczaca(df)
    sk_pm25 = sk[sk["stanowisko_id"] == 10956]
    assert list(sk_pm25["srednia_kroczaca"]) == [10.0, 20.0]

    ss = statystyki_stanowisk(df)
    wiersz = ss[ss["parametr"] == "PM2.5"].iloc[0]
    assert wiersz["minimum"] == 10.0
    assert wiersz["maksimum"] == 30.0
    assert wiersz["srednia"] == 20.0
    assert wiersz["mediana"] == 20.0
    assert wiersz["liczba"] == 2


def test_przekroczenia():
    df = pomiary_na_df(
        [
            Pomiar(12096, datetime(2026, 11, 28, 10, 0), 40.0),
            Pomiar(12096, datetime(2026, 11, 28, 11, 0), 50.0),
            Pomiar(12096, datetime(2026, 11, 28, 12, 0), 55.0),
            Pomiar(12096, datetime(2026, 11, 28, 13, 0), None),
            Pomiar(99999, datetime(2026, 11, 28, 10, 0), 999.0),
        ],
        [Stanowisko(12096, "PM10", JEDNOSTKA), Stanowisko(99999, "C6H6", JEDNOSTKA)],
    )

    res_naiwne = przekroczenie_naiwne(df, NORMY)
    res_wekt = przekroczenia(df, NORMY)

    assert list(res_naiwne["przekroczona"]) == [False, False, True, False, False]
    assert list(res_wekt["przekroczona"]) == [False, False, True, False, False]


def test_porownaj_stacje():
    s1 = Stanowisko(1, "PM10", JEDNOSTKA)
    s2 = Stanowisko(2, "PM10", JEDNOSTKA)
    s3 = Stanowisko(3, "PM10", JEDNOSTKA)
    s4 = Stanowisko(4, "CO", JEDNOSTKA)

    stacje = [
        Stacja(100, "Stacja A", "Lublin", [s1, s2]),
        Stacja(200, "Stacja B", "Warszawa", [s3, s4]),
    ]
    df = pomiary_na_df(
        [
            Pomiar(1, datetime(2026, 11, 28, 10, 0), 20.0),
            Pomiar(2, datetime(2026, 11, 28, 12, 0), 40.0),
            Pomiar(3, datetime(2026, 11, 28, 10, 0), 50.0),
            Pomiar(4, datetime(2026, 11, 28, 10, 0), 5000.0),
        ],
        [s1, s2, s3, s4],
    )

    tabela = porownaj_stacje(df, stacje, "PM10")
    assert list(tabela.columns) == [100, 200]
    assert tabela[100].iloc[0] == 30.0
    assert tabela[200].iloc[0] == 50.0
