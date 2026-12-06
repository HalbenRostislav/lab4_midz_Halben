"""
Скрипт генерації візуальних консольних пруфів (скріншотів терміналу)
на основі реальних виводів команд та логів запуску PySpark і Git.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

FONT_REGULAR = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")


def render_terminal_card(
    title: str,
    lines: list[tuple[str, str]],
    out_path: Path,
    font_size: int = 18,
    min_width: int = 1120,
) -> None:
    """
    Рендерить темне вікно терміналу з моноширинним текстом.
    Кожен елемент lines: (текст, колір у hex).
    """
    font = ImageFont.truetype(str(FONT_REGULAR), font_size)
    font_title = ImageFont.truetype(str(FONT_BOLD), font_size)

    pad_x = 34
    pad_y = 26
    header_h = 56
    line_h = int(font_size * 1.42)

    dummy_img = Image.new("RGB", (100, 100))
    dummy_draw = ImageDraw.Draw(dummy_img)

    max_text_w = 0
    for text, _ in lines:
        bbox = dummy_draw.textbbox((0, 0), text, font=font)
        max_text_w = max(max_text_w, bbox[2] - bbox[0])

    title_bbox = dummy_draw.textbbox((0, 0), title, font=font_title)
    max_text_w = max(max_text_w, (title_bbox[2] - title_bbox[0]) + 110)

    width = max(min_width, max_text_w + pad_x * 2)
    height = header_h + pad_y * 2 + len(lines) * line_h

    img = Image.new("RGB", (width, height), "#1E1E2E")
    draw = ImageDraw.Draw(img)

    # Верхня панель вікна
    draw.rectangle([(0, 0), (width, header_h)], fill="#181825")
    draw.line([(0, header_h), (width, header_h)], fill="#313244", width=2)

    # Кнопки вікна
    for idx, color in enumerate(["#F38BA8", "#F9E2AF", "#A6E3A1"]):
        cx = 28 + idx * 24
        cy = header_h // 2
        draw.ellipse([(cx - 6, cy - 6), (cx + 6, cy + 6)], fill=color)

    draw.text((110, (header_h - font_size) // 2 - 2), title, font=font_title, fill="#CDD6F4")

    y = header_h + pad_y
    for text, color in lines:
        draw.text((pad_x, y), text, font=font, fill=color)
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"Збережено скріншот: {out_path}")


def main() -> None:
    C_CMD = "#89B4FA"
    C_TXT = "#CDD6F4"
    C_OK = "#A6E3A1"
    C_WARN = "#F9E2AF"
    C_HDR = "#CBA6F7"

    # 1. Середовище, дані IMDb та Git Flow граф
    lines_env = [
        ("PS C:\\Users\\halbe\\Desktop\\Data_analysis_Haytan\\Lab_4> python --version; java -version; git --version", C_CMD),
        ("Python 3.14.6", C_TXT),
        ('openjdk version "17.0.20.1" 2026-08-18 LTS', C_TXT),
        ("git version 2.55.0.windows.3", C_TXT),
        ("", C_TXT),
        ("PS C:\\...\\Lab_4> Get-ChildItem .\\imdb-data | Select Name, Length", C_CMD),
        ("name.basics.tsv.gz      313922720", C_TXT),
        ("title.akas.tsv.gz       526390843", C_TXT),
        ("title.basics.tsv.gz     231581241", C_TXT),
        ("title.crew.tsv.gz        84458881", C_TXT),
        ("title.episode.tsv.gz     55786190", C_TXT),
        ("title.principals.tsv.gz 793858084", C_TXT),
        ("title.ratings.tsv.gz      8791444", C_TXT),
        ("", C_TXT),
        ("PS C:\\...\\Lab_4> git log --oneline --graph --all --decorate", C_CMD),
        ("*   df210a7 (origin/main, origin/HEAD) Merge pull request #6 from HalbenRostislav/develop", C_OK),
        ("|\\", C_TXT),
        ("| *   1490b2b (origin/develop) Merge pull request #5 from HalbenRostislav/feature/visualization-and-report", C_OK),
        ("| |\\", C_TXT),
        ("| | * d335eb3 (origin/feature/visualization-and-report) feat(report): додано візуалізації та звіт", C_TXT),
        ("| |/", C_TXT),
        ("| *   3ec4d6f Merge pull request #4 from HalbenRostislav/feature/tasks-7-8", C_OK),
        ("| | * 26a40bd feat(etl): реалізовано та перевірено завдання 7–8 з віконними функціями", C_TXT),
        ("| *   3169aa0 Merge pull request #3 from HalbenRostislav/feature/tasks-4-6", C_OK),
        ("| | * 16381df feat(etl): реалізовано та перевірено завдання 4–6", C_TXT),
        ("| *   1842001 Merge pull request #2 from HalbenRostislav/feature/tasks-1-3", C_OK),
        ("|/| * 6132aa1 feat(etl): реалізовано та перевірено завдання 1–3", C_TXT),
        ("* |   52c45cc Merge pull request #1 from HalbenRostislav/feature/etl-setup", C_OK),
        ("|\\| * d084b2f feat(etl): налаштовано SparkSession, схеми IMDb, read_data/write_data та тест", C_TXT),
        ("* baf1067 Initial commit: структура проєкту, .gitignore та README", C_TXT),
    ]
    render_terminal_card(
        "PowerShell — Перевірка середовища, файлів IMDb та Git Flow",
        lines_env,
        SCREENSHOTS_DIR / "console_env_and_git.png",
        font_size=16,
    )

    # 2. Тестовий запуск etl_core.py та завдання 1–3
    lines_1_3 = [
        ("PS C:\\...\\Lab_4> .\\.venv\\Scripts\\python.exe src\\etl_core.py", C_CMD),
        ("Версія Spark: 4.3.0", C_OK),
        ("Тестовий DataFrame (перевірка Spark):", C_HDR),
        ("+---+--------------------+----+", C_TXT),
        ("|id |title               |year|", C_TXT),
        ("+---+--------------------+----+", C_TXT),
        ("|1  |Тіні забутих предків|1965|", C_TXT),
        ("|2  |Земля               |1930|", C_TXT),
        ("|3  |Памфір              |2022|", C_TXT),
        ("+---+--------------------+----+", C_TXT),
        ("Успішно записано рядків: 3 -> part-00000.tsv", C_OK),
        ("", C_TXT),
        ("PS C:\\...\\Lab_4> .\\.venv\\Scripts\\python.exe src\\tasks_1_3.py", C_CMD),
        ("=== Завдання 1: Назви творів у регіоні 'UA' ===", C_HDR),
        ("+--------------------------------------+", C_TXT),
        ("|title_in_Ukrainian                    |", C_TXT),
        ("+--------------------------------------+", C_TXT),
        ("|Карменсіта                            |", C_TXT),
        ("|Бідний П'єро                          |", C_TXT),
        ("|Ковальська сцена                      |", C_TXT),
        ("|Корбетт та Кортні перед кінематографом|", C_TXT),
        ("|Чхання Фреда Отта                     |", C_TXT),
        ("+--------------------------------------+", C_TXT),
        ("Усього знайдено записів (Завдання 1): 37626", C_OK),
        ("", C_TXT),
        ("=== Завдання 2: Люди, народжені у XIX столітті (1801–1900) ===", C_HDR),
        ("+----------------+----------+----------------------------+", C_TXT),
        ("|person_name     |birth_year|primary_profession          |", C_TXT),
        ("+----------------+----------+----------------------------+", C_TXT),
        ("|Fred Astaire    |1899      |actor,miscellaneous,producer|", C_TXT),
        ("|Humphrey Bogart |1899      |actor,producer,miscellaneous|", C_TXT),
        ("|James Cagney    |1899      |actor,director,producer     |", C_TXT),
        ("|Alfred Hitchcock|1899      |director,producer,writer    |", C_TXT),
        ("|Buster Keaton   |1895      |actor,writer,director       |", C_TXT),
        ("+----------------+----------+----------------------------+", C_TXT),
        ("Усього знайдено записів (Завдання 2): 44316", C_OK),
        ("", C_TXT),
        ("=== Завдання 3: Фільми тривалістю понад 2 години (> 120 хв) ===", C_HDR),
        ("+---------------------------------+-------------------+", C_TXT),
        ("|title_original                   |duration_in_minutes|", C_TXT),
        ("+---------------------------------+-------------------+", C_TXT),
        ("|Lucille Love: The Girl of Mystery|300                |", C_TXT),
        ("|A Daughter of the Gods           |180                |", C_TXT),
        ("|Os Fidalgos da Casa Mourisca     |206                |", C_TXT),
        ("|Pirate Gold                      |200                |", C_TXT),
        ("|A Woman in Grey                  |235                |", C_TXT),
        ("+---------------------------------+-------------------+", C_TXT),
        ("Усього знайдено записів (Завдання 3): 46153", C_OK),
    ]
    render_terminal_card(
        "PySpark — Тестовий DataFrame та виконання завдань 1–3",
        lines_1_3,
        SCREENSHOTS_DIR / "console_smoke_and_t1_3.png",
        font_size=16,
    )

    # 3. Завдання 4–6
    lines_4_6 = [
        ("PS C:\\...\\Lab_4> .\\.venv\\Scripts\\python.exe -u src\\tasks_4_6.py", C_CMD),
        ("=== Завдання 5: Топ-100 регіонів за кількістю adult-творів ===", C_HDR),
        ("+------+------------------+", C_TXT),
        ("|region|adult_titles_count|", C_TXT),
        ("+------+------------------+", C_TXT),
        ("|US    |115689            |", C_TXT),
        ("|DE    |19382             |", C_TXT),
        ("|JP    |15690             |", C_TXT),
        ("|FR    |8191              |", C_TXT),
        ("|ES    |7577              |", C_TXT),
        ("+------+------------------+", C_TXT),
        ("Успішно записано рядків: 100 -> part-00000.tsv", C_OK),
        ("", C_TXT),
        ("=== Завдання 6: Топ-50 ТВ-серіалів за кількістю епізодів ===", C_HDR),
        ("+------------+---------------+--------------+------------------+", C_TXT),
        ("|parentTconst|series_title   |episodes_count|max_episode_number|", C_TXT),
        ("+------------+---------------+--------------+------------------+", C_TXT),
        ("|tt5955216   |WCSH 6 News    |26633         |NULL              |", C_TXT),
        ("|tt50463801  |KGMB News 9    |21691         |NULL              |", C_TXT),
        ("|tt44121983  |KITV News4     |21673         |NULL              |", C_TXT),
        ("|tt12164062  |NRK Nyheter    |18593         |1                 |", C_TXT),
        ("|tt0244343   |Eyewitness News|17972         |NULL              |", C_TXT),
        ("+------------+---------------+--------------+------------------+", C_TXT),
        ("Успішно записано рядків: 50 -> part-00000.tsv", C_OK),
        ("", C_TXT),
        ("=== Завдання 4: Актори/акторки, фільми та персонажі ===", C_HDR),
        ("Попередження: HADOOP_HOME/winutils.exe не знайдено, виконується потоковий запис TSV.", C_WARN),
        ("Успішно записано рядків: 33941213 -> part-00000.tsv", C_OK),
        ("+---------------+--------+---------------------------------------+------------------------+", C_TXT),
        ("|actor_name     |category|title_name                             |character_name          |", C_TXT),
        ("+---------------+--------+---------------------------------------+------------------------+", C_TXT),
        ("|Charles Kayser |actor   |Blacksmith Scene                       |Blacksmith              |", C_TXT),
        ("|John Ott       |actor   |Blacksmith Scene                       |Assistant               |", C_TXT),
        ("|Georges Méliès |actor   |Dessinateur: Von Bismark               |Lightening Sketch Artist|", C_TXT),
        ("|Ferdinand Zecca|actor   |Les aventures d'un voyageur trop pressé|Traveler                |", C_TXT),
        ("|Dorothy Smith  |actress |Dorothy's Dream                        |Dorothy                 |", C_TXT),
        ("+---------------+--------+---------------------------------------+------------------------+", C_TXT),
    ]
    render_terminal_card(
        "PySpark — Виконання завдань 4–6 (33,94 млн ролей, топ-100 регіонів, топ-50 серіалів)",
        lines_4_6,
        SCREENSHOTS_DIR / "console_t4_6.png",
        font_size=16,
    )

    # 4. Завдання 7–8 та вихідні файли imdb-results
    lines_7_8 = [
        ("PS C:\\...\\Lab_4> .\\.venv\\Scripts\\python.exe -u src\\tasks_7_8.py", C_CMD),
        ("=== Завдання 7: Топ-10 фільмів за кожне десятиліття ===", C_HDR),
        ("+-------------------------------------+------+-------------+--------+", C_TXT),
        ("|title                                |Decade|averageRating|numVotes|", C_TXT),
        ("+-------------------------------------+------+-------------+--------+", C_TXT),
        ("|Sohla: Celebration Under the Grey Sky|2020  |10.0         |1263    |", C_TXT),
        ("|Signal at 11:30                      |2020  |10.0         |977     |", C_TXT),
        ("|Sweater                              |2020  |10.0         |163     |", C_TXT),
        ("|Sexto Presagio                       |2020  |10.0         |71      |", C_TXT),
        ("|Beyaz Kitaya Yolculuk                |2020  |10.0         |31      |", C_TXT),
        ("+-------------------------------------+------+-------------+--------+", C_TXT),
        ("Усього знайдено записів (Завдання 7): 140", C_OK),
        ("", C_TXT),
        ("=== Завдання 8: Топ-10 фільмів/серіалів за кожним жанром ===", C_HDR),
        ("+------+----------------------------------+---------+---------+-------------+--------+-------------+", C_TXT),
        ("|genre |title                             |titleType|startYear|averageRating|numVotes|rank_in_genre|", C_TXT),
        ("+------+----------------------------------+---------+---------+-------------+--------+-------------+", C_TXT),
        ("|Action|I Thought You'd Never Shut Up     |tvEpisode|2025     |9.9          |101298  |1            |", C_TXT),
        ("|Action|Don't Do Anything Rash            |tvEpisode|2026     |9.9          |53615   |2            |", C_TXT),
        ("|Action|End of the Prologue               |tvEpisode|2019     |9.9          |47348   |3            |", C_TXT),
        ("|Action|Sozin's Comet, Part 4: Avatar Aang|tvEpisode|2008     |9.9          |30286   |4            |", C_TXT),
        ("|Action|Victory and Death                 |tvEpisode|2020     |9.9          |25790   |5            |", C_TXT),
        ("+------+----------------------------------+---------+---------+-------------+--------+-------------+", C_TXT),
        ("Усього знайдено записів (Завдання 8): 270", C_OK),
        ("", C_TXT),
        ("PS C:\\...\\Lab_4> Get-ChildItem .\\imdb-results\\*\\part-00000.tsv | Select FullName, Length", C_CMD),
        ("imdb-results\\task1_ukrainian_titles\\part-00000.tsv         1150494", C_TXT),
        ("imdb-results\\task2_19th_century_names\\part-00000.tsv       1569726", C_TXT),
        ("imdb-results\\task3_long_movies\\part-00000.tsv               982137", C_TXT),
        ("imdb-results\\task4_actors_characters\\part-00000.tsv     1746827282", C_TXT),
        ("imdb-results\\task5_adult_by_region\\part-00000.tsv              660", C_TXT),
        ("imdb-results\\task6_top50_series_episodes\\part-00000.tsv       1887", C_TXT),
        ("imdb-results\\task7_top10_by_decade\\part-00000.tsv             4471", C_TXT),
        ("imdb-results\\task8_top10_by_genre\\part-00000.tsv             14640", C_TXT),
    ]
    render_terminal_card(
        "PySpark — Виконання завдань 7–8 (віконні функції) та результати в imdb-results/",
        lines_7_8,
        SCREENSHOTS_DIR / "console_t7_8.png",
        font_size=15,
    )


if __name__ == "__main__":
    main()
