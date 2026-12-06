"""
Скрипт побудови візуалізацій (PNG, dpi=250) на основі результатів ETL-конвеєра IMDb.
Усі підписи, заголовки та легенди оформлені українською мовою.
"""

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "imdb-results"
FIGURES_DIR = BASE_DIR / "figures"


def setup_plot_style() -> None:
    """Налаштовує єдину візуальну тему та шрифти з підтримкою кирилиці."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.titlesize"] = 12
    plt.rcParams["axes.titleweight"] = "bold"
    plt.rcParams["axes.labelsize"] = 10
    plt.rcParams["xtick.labelsize"] = 9
    plt.rcParams["ytick.labelsize"] = 9


def plot_task2_birth_years() -> None:
    """Графік 1 (Завдання 2): розподіл народжених у XIX ст. за десятиліттями."""
    df = pd.read_csv(RESULTS_DIR / "task2_19th_century_names/part-00000.tsv", sep="\t")
    df["decade_start"] = ((df["birth_year"] - 1) // 10) * 10 + 1
    counts = df["decade_start"].value_counts().sort_index()
    labels = [f"{y}–{y + 9}" for y in counts.index]

    fig, ax = plt.subplots(figsize=(10.5, 5.5), constrained_layout=True)
    bars = ax.bar(labels, counts.values, color="#2B6CB0", edgecolor="#1A365D", width=0.68)

    for bar, val in zip(bars, counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(counts.values) * 0.015,
            f"{val:,}".replace(",", " "),
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    ax.set_title("Розподіл діячів кіно IMDb, народжених у XIX ст. (1801–1900), за десятиліттями")
    ax.set_xlabel("Десятиліття народження")
    ax.set_ylabel("Кількість осіб")
    ax.set_ylim(0, max(counts.values) * 1.13)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " ")))
    plt.xticks(rotation=25, ha="right")

    fig.savefig(FIGURES_DIR / "fig1_task2_birth_years.png", dpi=250)
    plt.close(fig)


def plot_task3_long_movies() -> None:
    """Графік 2 (Завдання 3): розподіл тривалості (121–300 хв) та топ-10 найдовших фільмів."""
    df = pd.read_csv(RESULTS_DIR / "task3_long_movies/part-00000.tsv", sep="\t")
    main_range = df[(df["duration_in_minutes"] > 120) & (df["duration_in_minutes"] <= 300)]
    median_val = df["duration_in_minutes"].median()

    top10 = df.sort_values("duration_in_minutes", ascending=False).head(10).copy()
    top10["duration_hours"] = top10["duration_in_minutes"] / 60.0
    top10["short_title"] = top10["title_original"].apply(
        lambda s: s if len(str(s)) <= 28 else str(s)[:25] + "..."
    )
    top10 = top10.iloc[::-1]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.5), constrained_layout=True)

    ax1.hist(main_range["duration_in_minutes"], bins=36, color="#319795", edgecolor="white", alpha=0.9)
    ax1.axvline(median_val, color="#C53030", linestyle="--", linewidth=1.8, label=f"Медіана: {median_val:.0f} хв")
    ax1.set_title("Розподіл тривалості фільмів (121–300 хв)")
    ax1.set_xlabel("Тривалість (хвилини)")
    ax1.set_ylabel("Кількість фільмів")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " ")))
    ax1.legend(loc="upper right")

    bars = ax2.barh(top10["short_title"], top10["duration_hours"], color="#DD6B20", edgecolor="#7B341E")
    for bar, hours in zip(bars, top10["duration_hours"]):
        ax2.text(
            bar.get_width() + max(top10["duration_hours"]) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{hours:.0f} год",
            va="center",
            fontsize=8.5,
        )
    ax2.set_title("Топ-10 найдовших фільмів у вибірці (> 2 год)")
    ax2.set_xlabel("Тривалість (години)")
    ax2.set_xlim(0, max(top10["duration_hours"]) * 1.18)

    fig.suptitle("Аналіз тривалості повнометражних фільмів понад 2 години (усього 46 153 стрічки)", fontsize=13, fontweight="bold")
    fig.savefig(FIGURES_DIR / "fig2_task3_long_movies.png", dpi=250)
    plt.close(fig)


def plot_task4_actors_summary() -> None:
    """Графік 3 (Завдання 4): співвідношення категорій ролей та топ-10 акторів за кількістю ролей."""
    cat_cnt: Counter[str] = Counter()
    actor_cnt: Counter[str] = Counter()

    tsv_path = RESULTS_DIR / "task4_actors_characters/part-00000.tsv"
    with open(tsv_path, "r", encoding="utf-8") as f:
        _ = f.readline()
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                actor_cnt[parts[0]] += 1
                cat_cnt[parts[1]] += 1

    top10_actors = actor_cnt.most_common(10)
    names = [x[0] for x in reversed(top10_actors)]
    roles = [x[1] for x in reversed(top10_actors)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), constrained_layout=True, gridspec_kw={"width_ratios": [1, 1.5]})

    cats = ["Актори (actor)", "Акторки (actress)"]
    cat_vals = [cat_cnt.get("actor", 0) / 1e6, cat_cnt.get("actress", 0) / 1e6]
    bars1 = ax1.bar(cats, cat_vals, color=["#2B6CB0", "#B83280"], width=0.52)
    for bar, v in zip(bars1, cat_vals):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(cat_vals) * 0.02,
            f"{v:.2f} млн",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    ax1.set_title("Розподіл ролей за категорією")
    ax1.set_ylabel("Кількість записів (млн)")
    ax1.set_ylim(0, max(cat_vals) * 1.16)

    bars2 = ax2.barh(names, roles, color="#4C51BF", edgecolor="#322659")
    for bar, v in zip(bars2, roles):
        ax2.text(
            bar.get_width() + max(roles) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{v:,}".replace(",", " "),
            va="center",
            fontsize=8.5,
        )
    ax2.set_title("Топ-10 виконавців за кількістю зафіксованих ролей")
    ax2.set_xlabel("Кількість ролей")
    ax2.set_xlim(0, max(roles) * 1.18)

    fig.suptitle("Статистика акторських ролей та персонажів IMDb (33 941 213 записів)", fontsize=13, fontweight="bold")
    fig.savefig(FIGURES_DIR / "fig3_task4_actors_summary.png", dpi=250)
    plt.close(fig)


def plot_task5_adult_regions() -> None:
    """Графік 4 (Завдання 5): топ-20 регіонів за кількістю adult-творів."""
    df = pd.read_csv(RESULTS_DIR / "task5_adult_by_region/part-00000.tsv", sep="\t", keep_default_na=False)
    top20 = df.head(20).iloc[::-1]

    fig, ax = plt.subplots(figsize=(10.5, 6.5), constrained_layout=True)
    bars = ax.barh(top20["region"], top20["adult_titles_count"], color="#C53030", edgecolor="#742A2A")

    for bar, val in zip(bars, top20["adult_titles_count"]):
        ax.text(
            bar.get_width() + max(top20["adult_titles_count"]) * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,}".replace(",", " "),
            va="center",
            fontsize=8.5,
        )

    ax.set_title("Топ-20 регіонів за кількістю фільмів/серіалів категорії «adult» (із топ-100)")
    ax.set_xlabel("Кількість унікальних творів")
    ax.set_ylabel("Код регіону (ISO / IMDb)")
    ax.set_xlim(0, max(top20["adult_titles_count"]) * 1.15)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " ")))

    fig.savefig(FIGURES_DIR / "fig4_task5_adult_regions.png", dpi=250)
    plt.close(fig)


def plot_task6_top_series() -> None:
    """Графік 5 (Завдання 6): топ-15 ТВ-серіалів за кількістю епізодів."""
    df = pd.read_csv(RESULTS_DIR / "task6_top50_series_episodes/part-00000.tsv", sep="\t")
    top15 = df.head(15).copy()
    top15["short_name"] = top15["series_title"].apply(
        lambda s: s if len(str(s)) <= 30 else str(s)[:27] + "..."
    )
    top15 = top15.iloc[::-1]

    fig, ax = plt.subplots(figsize=(11, 6.2), constrained_layout=True)
    bars = ax.barh(top15["short_name"], top15["episodes_count"], color="#2F855A", edgecolor="#1C4532")

    for bar, val in zip(bars, top15["episodes_count"]):
        ax.text(
            bar.get_width() + max(top15["episodes_count"]) * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,}".replace(",", " "),
            va="center",
            fontsize=8.5,
        )

    ax.set_title("Топ-15 ТВ-серіалів за кількістю епізодів (із топ-50)")
    ax.set_xlabel("Кількість епізодів у базі IMDb")
    ax.set_ylabel("Оригінальна назва серіалу")
    ax.set_xlim(0, max(top15["episodes_count"]) * 1.15)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " ")))

    fig.savefig(FIGURES_DIR / "fig5_task6_top_series_episodes.png", dpi=250)
    plt.close(fig)


def plot_task7_decades() -> None:
    """Графік 6 (Завдання 7): середній рейтинг та максимум голосів у топ-10 фільмів по десятиліттях."""
    df = pd.read_csv(RESULTS_DIR / "task7_top10_by_decade/part-00000.tsv", sep="\t")
    agg = (
        df.groupby("Decade", as_index=False)
        .agg(avg_rating=("averageRating", "mean"), max_votes=("numVotes", "max"))
        .sort_values("Decade")
    )
    decades_str = [f"{int(d)}-ті" for d in agg["Decade"]]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.0), sharex=True, constrained_layout=True)

    ax1.plot(decades_str, agg["avg_rating"], marker="o", linewidth=2.2, color="#2B6CB0", label="Середній рейтинг топ-10")
    for x, y in zip(decades_str, agg["avg_rating"]):
        ax1.text(x, y + 0.14, f"{y:.2f}", ha="center", va="bottom", fontsize=8)
    ax1.set_title("Динаміка рейтингу та кількості голосів у топ-10 фільмів за десятиліттями")
    ax1.set_ylabel("Середня оцінка (IMDb)")
    ax1.set_ylim(3.5, 10.9)
    ax1.legend(loc="lower right")

    bars = ax2.bar(decades_str, agg["max_votes"], color="#805AD5", edgecolor="#44337A", width=0.62)
    ax2.set_yscale("log")
    for bar, v in zip(bars, agg["max_votes"]):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            v * 1.25,
            f"{v:,}".replace(",", " "),
            ha="center",
            va="bottom",
            fontsize=7.5,
            rotation=25,
        )
    ax2.set_xlabel("Десятиліття випуску")
    ax2.set_ylabel("Макс. кількість голосів (лог. шкала)")
    ax2.set_ylim(10, max(agg["max_votes"]) * 8)
    plt.xticks(rotation=30, ha="right")

    fig.savefig(FIGURES_DIR / "fig6_task7_decades_popularity.png", dpi=250)
    plt.close(fig)


def plot_task8_genres() -> None:
    """Графік 7 (Завдання 8): середній рейтинг топ-10 по 27 жанрах і структура за типами творів."""
    df = pd.read_csv(RESULTS_DIR / "task8_top10_by_genre/part-00000.tsv", sep="\t")
    genre_agg = (
        df.groupby("genre", as_index=False)
        .agg(avg_rating=("averageRating", "mean"))
        .sort_values("avg_rating", ascending=True)
    )

    type_counts = df["titleType"].value_counts()
    top_types = type_counts.head(5).copy()
    other_sum = type_counts.iloc[5:].sum()
    if other_sum > 0:
        top_types["Інші типи"] = other_sum

    type_labels_ua = {
        "tvEpisode": "Епізоди серіалів (tvEpisode)",
        "movie": "Фільми (movie)",
        "tvSeries": "Серіали (tvSeries)",
        "tvMiniSeries": "Міні-серіали (tvMiniSeries)",
        "short": "Короткометражки (short)",
        "Інші типи": "Інші типи",
    }
    labels = [type_labels_ua.get(k, k) for k in top_types.index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7.2), constrained_layout=True, gridspec_kw={"width_ratios": [1.5, 1]})

    bars = ax1.barh(genre_agg["genre"], genre_agg["avg_rating"], color="#3182CE", edgecolor="#1A365D")
    for bar, val in zip(bars, genre_agg["avg_rating"]):
        ax1.text(
            bar.get_width() + 0.03,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f}",
            va="center",
            fontsize=8,
        )
    ax1.set_title("Середній рейтинг топ-10 творів за жанром (numVotes >= 1000)")
    ax1.set_xlabel("Середній рейтинг IMDb")
    ax1.set_xlim(7.0, 10.45)

    y_pos = range(len(labels))
    bars2 = ax2.barh(list(reversed(labels)), list(reversed(top_types.values)), color="#D69E2E", edgecolor="#744210")
    for bar, val in zip(bars2, reversed(top_types.values)):
        pct = val / len(df) * 100
        ax2.text(
            bar.get_width() + max(top_types.values) * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{val} ({pct:.1f}%)",
            va="center",
            fontsize=8.5,
        )
    ax2.set_title("Типи творів у топ-10 (n = 270)")
    ax2.set_xlabel("Кількість позицій у рейтингу")
    ax2.set_xlim(0, max(top_types.values) * 1.28)

    fig.suptitle("Аналіз найпопулярніших фільмів і серіалів у розрізі 27 жанрів IMDb", fontsize=13, fontweight="bold")
    fig.savefig(FIGURES_DIR / "fig7_task8_genres_analysis.png", dpi=250)
    plt.close(fig)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    setup_plot_style()

    print("Побудова графіка 1 (Завдання 2)...", flush=True)
    plot_task2_birth_years()
    print("Побудова графіка 2 (Завдання 3)...", flush=True)
    plot_task3_long_movies()
    print("Побудова графіка 3 (Завдання 4)...", flush=True)
    plot_task4_actors_summary()
    print("Побудова графіка 4 (Завдання 5)...", flush=True)
    plot_task5_adult_regions()
    print("Побудова графіка 5 (Завдання 6)...", flush=True)
    plot_task6_top_series()
    print("Побудова графіка 6 (Завдання 7)...", flush=True)
    plot_task7_decades()
    print("Побудова графіка 7 (Завдання 8)...", flush=True)
    plot_task8_genres()

    print(f"Усі 7 графіків збережено у {FIGURES_DIR}", flush=True)


if __name__ == "__main__":
    main()
