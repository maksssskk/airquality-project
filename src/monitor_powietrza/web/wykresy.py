from io import BytesIO

import matplotlib.colors as mcolors
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Polygon
from matplotlib.ticker import MaxNLocator

from monitor_powietrza.model import Norma, Pomiar


def _stylizuj_osie(ax) -> None:
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#E2E8F0")
    ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(axis="both", length=0, colors="#64748B", labelsize=9, pad=8)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
    ax.grid(axis="y", linestyle="-", linewidth=0.8, color="#F1F5F9")
    ax.set_axisbelow(True)


def _formatuj_os_czasu(ax) -> None:
    locator = mdates.AutoDateLocator(minticks=4, maxticks=6)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))


def _wypelnij_gradient(ax, czasy, wartosci, kolor: str) -> None:
    if len(czasy) < 2:
        return
    x_num = mdates.date2num(czasy)
    if x_num.min() == x_num.max():
        return
    y_arr = np.asarray(wartosci, dtype=float)
    ymin, ymax = ax.get_ylim()
    rgba = np.zeros((256, 1, 4))
    rgba[:, 0, :3] = mcolors.to_rgb(kolor)
    rgba[:, 0, 3] = np.linspace(0.0, 0.24, 256)
    im = ax.imshow(
        rgba,
        aspect="auto",
        extent=[x_num.min(), x_num.max(), ymin, ymax],
        origin="lower",
        zorder=1,
    )
    verts = [(x_num[0], ymin), *zip(x_num, y_arr), (x_num[-1], ymin)]
    poly = Polygon(verts, closed=True, facecolor="none", edgecolor="none")
    ax.add_patch(poly)
    im.set_clip_path(poly)


def _ustaw_zakres_y(ax, wartosci: list[float], norma: Norma | None, pokaz_norme: bool) -> None:
    maks = max(wartosci)
    if pokaz_norme and norma is not None:
        maks = max(maks, norma.limit)
    gorny = maks * 1.24 if maks > 0 else 10.0
    ax.set_ylim(0, gorny)


def _rysuj_linie_z_poswiata(ax, czasy, wartosci, kolor: str, etykieta: str, zorder: int = 3) -> None:
    ax.plot(
        czasy,
        wartosci,
        color=kolor,
        linewidth=6.5,
        alpha=0.10,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=zorder,
    )
    ax.plot(
        czasy,
        wartosci,
        color=kolor,
        linewidth=2.4,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=zorder + 1,
        label=etykieta,
    )
    ax.scatter(
        [czasy[-1]],
        [wartosci[-1]],
        color=kolor,
        alpha=0.20,
        s=150,
        zorder=zorder + 2,
    )
    ax.scatter(
        [czasy[-1]],
        [wartosci[-1]],
        color="#FFFFFF",
        edgecolor=kolor,
        linewidth=2.4,
        s=46,
        zorder=zorder + 3,
    )


def wykres_czasowy(pomiary: list[Pomiar], parametr: str, norma: Norma | None = None) -> bytes:
    """Generuje wykres liniowy PNG przedstawiający zmiany stężenia wybranego parametru w czasie."""

    fig = Figure(figsize=(9.5, 4.6), dpi=170, facecolor="#FFFFFF")
    ax = fig.add_subplot(1, 1, 1)
    _stylizuj_osie(ax)

    dane = sorted((p for p in pomiary if p.wartosc is not None), key=lambda p: p.czas)
    czasy = [p.czas for p in dane]
    wartosci = [float(p.wartosc) for p in dane]

    tytul = f"Pomiary: {parametr} (µg/m³)"
    if norma is not None:
        tytul = f"{tytul}  ·  Norma: {norma.limit:.0f} µg/m³"

    if not dane:
        ax.text(0.5, 0.5, "Brak danych pomiarowych!", ha="center", va="center", color="#64748B", fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    else:
        pokaz_norme = norma is not None and max(wartosci) >= norma.limit * 0.6
        _ustaw_zakres_y(ax, wartosci, norma, pokaz_norme)
        _formatuj_os_czasu(ax)
        ax.margins(x=0.03)

        _rysuj_linie_z_poswiata(ax, czasy, wartosci, "#1D4ED8", parametr, zorder=3)
        _wypelnij_gradient(ax, czasy, wartosci, "#1D4ED8")

        ax.annotate(
            f"{wartosci[-1]:.1f}",
            xy=(czasy[-1], wartosci[-1]),
            xytext=(0, 11),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#FFFFFF",
            bbox={"boxstyle": "round,pad=0.32", "facecolor": "#0F172A", "edgecolor": "none"},
            zorder=10,
        )

        if pokaz_norme and norma is not None:
            ax.axhline(
                norma.limit,
                color="#64748B", 
                linestyle="--",
                linewidth=1.3,
                alpha=0.85,
                zorder=2,
                label=f"Poziom odniesienia ({norma.limit} µg/m³)",
            )
            ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor="#475569")

    ax.set_title(tytul, loc="left", pad=16, fontsize=12, fontweight="bold", color="#0F172A")

    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.22, facecolor="#FFFFFF")
    return buf.getvalue()


def wykres_porownawczy(serie: dict[str, list[Pomiar]], parametr: str, norma: Norma | None = None) -> bytes:
    """Generuje wykres PNG porównujący przebieg pomiarów dla wybranych stacji."""

    fig = Figure(figsize=(9.5, 4.6), dpi=170, facecolor="#FFFFFF")
    ax = fig.add_subplot(1, 1, 1)
    _stylizuj_osie(ax)

    paleta = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    wszystkie_wartosci: list[float] = []
    aktywne_serie: list[tuple[str, list, list[float], str]] = []

    for idx, (nazwa, pomiary) in enumerate(serie.items()):
        dane = sorted((p for p in pomiary if p.wartosc is not None), key=lambda p: p.czas)
        if dane:
            czasy = [p.czas for p in dane]
            wartosci = [float(p.wartosc) for p in dane]
            wszystkie_wartosci.extend(wartosci)
            aktywne_serie.append((nazwa, czasy, wartosci, paleta[idx % len(paleta)]))

    tytul = f"Porównanie stacji — {parametr} (µg/m³)"
    if norma is not None:
        tytul = f"{tytul}  ·  Norma: {norma.limit:.0f} µg/m³"

    if not aktywne_serie:
        ax.text(0.5, 0.5, "Brak danych do porównania!", ha="center", va="center", color="#64748B", fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    else:
        pokaz_norme = norma is not None and max(wszystkie_wartosci) >= norma.limit * 0.6
        _ustaw_zakres_y(ax, wszystkie_wartosci, norma, pokaz_norme)
        _formatuj_os_czasu(ax)
        ax.margins(x=0.03)

        for idx, (nazwa, czasy, wartosci, kolor) in enumerate(aktywne_serie):
            _rysuj_linie_z_poswiata(ax, czasy, wartosci, kolor, nazwa, zorder=3 + idx * 4)

        if pokaz_norme and norma is not None:
            ax.axhline(
                norma.limit,
                color="#64748B",
                linestyle="--",
                linewidth=1.3,
                alpha=0.85,
                zorder=2,
                label=f"Poziom odniesienia ({norma.limit} µg/m³)",
            )

        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.18),
            ncol=2,
            frameon=False,
            fontsize=9,
            labelcolor="#334155",
        )

    ax.set_title(tytul, loc="left", pad=16, fontsize=12, fontweight="bold", color="#0F172A")

    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.22, facecolor="#FFFFFF")
    return buf.getvalue()
