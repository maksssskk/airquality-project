import math

import numpy as np
import pandas as pd

from monitor_powietrza.model import Norma, Pomiar, Stacja, Stanowisko


def pomiary_na_df(pomiary: list[Pomiar], stanowiska: list[Stanowisko]) -> pd.DataFrame:
    """Przetwarza dane z listy na DataFrame."""
    pomiary_df = pd.DataFrame(
        {
            "stanowisko_id": [p.stanowisko_id for p in pomiary],
            "czas": [p.czas for p in pomiary],
            "wartosc": [p.wartosc for p in pomiary],
        }
    )
    pomiary_df["stanowisko_id"] = pomiary_df["stanowisko_id"].astype("int64")
    pomiary_df["czas"] = pd.to_datetime(pomiary_df["czas"]).astype("datetime64[us]")
    pomiary_df["wartosc"] = pomiary_df["wartosc"].astype(float)

    stanowiska_df = pd.DataFrame(
        {
            "stanowisko_id": [s.id for s in stanowiska],
            "parametr": [s.parametr for s in stanowiska],
            "jednostka": [s.jednostka for s in stanowiska],
        }
    )
    stanowiska_df["stanowisko_id"] = stanowiska_df["stanowisko_id"].astype("int64")
    stanowiska_df["parametr"] = stanowiska_df["parametr"].astype(str)
    stanowiska_df["jednostka"] = stanowiska_df["jednostka"].astype(str)

    merge = pd.merge(
        pomiary_df,
        stanowiska_df,
        on="stanowisko_id",
        how="left",
        validate="many_to_one",
    )
    return merge


def wyczysc_pomiary(df: pd.DataFrame) -> pd.DataFrame:
    """Czyści dane w DataFrame(braki, duplikaty, wartości odstające)."""
    if df.empty:
        return df.assign(czy_odstajacy=pd.Series(dtype="bool"))
    sort_df = df.sort_values(by=["stanowisko_id", "czas"])
    sort_df = sort_df.drop_duplicates(subset=["stanowisko_id", "czas"], keep="last")

    res = []
    for st_id, grupa in sort_df.groupby("stanowisko_id"):
        grupa = grupa.assign(wartosc=grupa["wartosc"].where(grupa["wartosc"] >= 0))
        grupa = (
            grupa.set_index("czas")
            .resample("h")
            .asfreq()
            .reset_index()
            .assign(
                stanowisko_id=st_id,
                parametr=grupa["parametr"].iloc[0],
                jednostka=grupa["jednostka"].iloc[0],
            )
        )
        if grupa['wartosc'].notna().any():
            q1, q3 = np.nanpercentile(grupa['wartosc'], [25, 75])
            iqr = q3 - q1
            mask = (grupa['wartosc'] < q1 - 1.5 * iqr) | (grupa['wartosc'] > q3 + 1.5 * iqr)
        else:
            mask = pd.Series(False, index=grupa.index)
        res.append(grupa.assign(czy_odstajacy=mask))
    return pd.concat(res, ignore_index=True)


def przelicz_co_mg(df: pd.DataFrame) -> pd.DataFrame:
    """Przelicza stężenie tlenku węgla (CO) z µg/m³ na mg/m³."""
    new_p = np.where(df["parametr"] == "CO", df["wartosc"] / 1000.0, df["wartosc"])
    new_j = np.where(df["parametr"] == "CO", "mg/m³", df["jednostka"])
    return df.assign(wartosc=new_p, jednostka=new_j)


MIN_UDZIAL_DOBY = 0.75


def srednie_dobowe(df: pd.DataFrame, min_udzial: float = MIN_UDZIAL_DOBY) -> pd.DataFrame:
    """Oblicza średnią dobową wartość."""
    prog = math.ceil(24 * min_udzial)
    res = (
        df.assign(data=df["czas"].dt.floor("D"))
        .groupby(["stanowisko_id", "data"], as_index=False)
        .agg(srednia=("wartosc", "mean"), ilosc=("wartosc", "count"))
    )
    return res.assign(srednia=res["srednia"].where(res["ilosc"] >= prog)).drop(
        columns=["ilosc"]
    )


def srednia_kroczaca(df: pd.DataFrame, okno: str = "24h") -> pd.DataFrame:
    """Oblicza średnią kroczącą wartość."""
    sort = df.sort_values(["stanowisko_id", "czas"])
    m_avg = (
        sort.groupby("stanowisko_id")
        .rolling(okno, on="czas", min_periods=1)["wartosc"]
        .mean()
    )
    return sort.assign(srednia_kroczaca=m_avg.to_numpy())


def statystyki_stanowisk(df: pd.DataFrame) -> pd.DataFrame:
    """Oblicza podstawowe statystyki(minimum, maksimum, średnia, mediana, liczba wartości)."""
    res = df.groupby(["stanowisko_id", "parametr"], as_index=False).agg(
        minimum=("wartosc", "min"),
        maksimum=("wartosc", "max"),
        srednia=("wartosc", "mean"),
        mediana=("wartosc", "median"),
        liczba=("wartosc", "count"),
    )
    return res


NORMY: dict[str, Norma] = {
    "PM10": Norma("PM10", 50.0),
    "PM2.5": Norma("PM2.5", 25.0),
    "NO2": Norma("NO2", 200.0),
    "SO2": Norma("SO2", 350.0),
    "O3": Norma("O3", 120.0),
    "CO": Norma("CO", 10000.0),
}


def przekroczenie_naiwne(df: pd.DataFrame, normy: dict[str, Norma]) -> pd.DataFrame:
    """Sprawdza przekroczenia norm dla każdego pomiaru w sposób iteracyjny."""

    res = []
    for p, w in zip(df["parametr"], df["wartosc"]):
        if p in normy:
            norma = normy[p]
            wynik = norma.przekroczona(w)
            res.append(wynik)
        else:
            wynik = False
            res.append(wynik)
    return df.assign(przekroczona=res)


def przekroczenia(df: pd.DataFrame, normy: dict[str, Norma]) -> pd.DataFrame:
    """Wektoryzowanie sprawdza, czy wartości pomiarów przekraczają zadane normy."""

    limity = {p: n.limit for p, n in normy.items()}
    przekroczona = df['wartosc'] > df['parametr'].map(limity)
    return df.assign(przekroczona=przekroczona)


def porownaj_stacje(df: pd.DataFrame, stacje: list[Stacja], parametr: str, czestotliwosc="D"):
    """Tworzy tabelę przestawną porównującą średnie stężenia wybranego parametru między stacjami."""

    d = {}
    for s in stacje:
        for st in s.stanowiska:
            d[st.id] = s.id

    sort = df[df["parametr"] == parametr]
    sort = sort.assign(
        stacja_id=sort["stanowisko_id"].map(d),
        okres=sort["czas"].dt.floor(czestotliwosc),
    )
    table = sort.pivot_table(
        index="okres", columns="stacja_id", values="wartosc", aggfunc="mean"
    )
    return table
