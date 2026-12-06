"""
Генератор фінального звіту з лабораторної роботи №4 у форматі .docx.
Автоматично підтягує актуальні лістинги коду з src/ та графіки з figures/.
"""

from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor


BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
FIGURES_DIR = BASE_DIR / "figures"
REPORT_PATH = BASE_DIR / "report" / "Звіт_Лабораторна_4_Галбен.docx"


def set_cell_shading(cell, fill_hex: str) -> None:
    """Встановлює фонову заливку комірки таблиці."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_paragraph_shading(paragraph, fill_hex: str = "F4F6F8") -> None:
    """Додає легку фонову заливку та рамку для блоку коду."""
    p_pr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    p_pr.append(shd)
    borders = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "4")
        b.set(qn("w:color"), "D0D7DE")
        borders.append(b)
    p_pr.append(borders)


def add_heading_1(doc: docx.Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.bold = True


def add_heading_2(doc: docx.Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = True


def add_body(doc: docx.Document, text: str, first_line_cm: float = 1.25) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(first_line_cm)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_bullet(doc: docx.Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_code_block(doc: docx.Document, title: str, code_text: str) -> None:
    caption = doc.add_paragraph()
    caption.paragraph_format.space_before = Pt(6)
    caption.paragraph_format.space_after = Pt(2)
    caption.paragraph_format.keep_with_next = True
    r_cap = caption.add_run(title)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(12)
    r_cap.italic = True

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.05
    set_paragraph_shading(p, "F6F8FA")
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(36, 41, 47)


def add_table(doc: docx.Document, headers: list[str], rows: list[list[str]], caption: str | None = None) -> None:
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(3)
        cp.paragraph_format.keep_with_next = True
        rc = cp.add_run(caption)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(12)
        rc.bold = True

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        set_cell_shading(cell, "E2E8F0")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.bold = True

    for i, row_vals in enumerate(rows, start=1):
        for j, val in enumerate(row_vals):
            cell = table.rows[i].cells[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def add_figure(doc: docx.Document, image_path: Path, caption: str, width_inches: float = 6.3) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(image_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(12)
    r_cap.italic = True


def build_title_page(doc: docx.Document) -> None:
    """Формує титульний аркуш відповідно до оформлення попередніх звітів."""
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(36)
    r0_top = p0.add_run(
        "МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ\n"
        "НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ «ПОЛТАВСЬКА ПОЛІТЕХНІКА\n"
        "ІМЕНІ ЮРІЯ КОНДРАТЮКА»\n\n"
    )
    r0_top.font.name = "Times New Roman"
    r0_top.font.size = Pt(13)
    r0_top.bold = True

    r0_sub = p0.add_run(
        "Навчально-науковий інститут інформаційних технологій і робототехніки\n"
        "Кафедра комп’ютерних та інформаційних технологій і систем"
    )
    r0_sub.font.name = "Times New Roman"
    r0_sub.font.size = Pt(12)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(48)
    p1.paragraph_format.space_after = Pt(64)
    r1_title = p1.add_run("ЗВІТ\n")
    r1_title.font.name = "Times New Roman"
    r1_title.font.size = Pt(18)
    r1_title.bold = True

    r1_body = p1.add_run(
        "про виконання лабораторної роботи № 4\n"
        "з навчальної дисципліни «Методи та засоби інженерії даних та знань»\n"
        "на тему: «Створення ETL-конвеєра для обробки даних»\n"
        "(Варіант 2)"
    )
    r1_body.font.name = "Times New Roman"
    r1_body.font.size = Pt(14)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p2.paragraph_format.left_indent = Cm(8.5)
    p2.paragraph_format.space_after = Pt(72)
    r2 = p2.add_run(
        "Виконав:\n"
        "студент групи 502-ТН\n"
        "спеціальності F3 «Комп'ютерні науки»\n"
        "Галбен Ростислав Русланович\n\n"
        "Перевірила:\n"
        "Гайтан Олена Миколаївна"
    )
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("Полтава 2026")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(12)

    doc.add_page_break()


def main() -> None:
    doc = docx.Document()

    # Налаштування полів сторінки за ДСТУ
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(14)

    build_title_page(doc)

    # 1. Мета роботи та посилання на репозиторій
    add_heading_1(doc, "1. Мета роботи та організація репозиторію")
    add_body(
        doc,
        "Мета лабораторної роботи полягає в опануванні принципів побудови ETL-конвеєрів на базі "
        "розподіленого рушія Apache Spark (PySpark) для обробки великих наборів даних IMDb, "
        "застосуванні DataFrame API та віконних функцій, а також закріпленні навичок командної "
        "роботи через Git Flow.",
    )
    add_body(
        doc,
        "Вихідний код проєкту, файли конфігурації та побудовані діаграми розміщено у публічному "
        "репозиторії GitHub: https://github.com/HalbenRostislav/lab4_midz_Halben",
    )
    add_body(
        doc,
        "Робота велася за моделлю Git Flow. У гілці main зафіксовано базову структуру проєкту "
        "та файл .gitignore (який виключає з індексації каталоги imdb-data/ та imdb-results/, "
        "файли *.tsv, *.gz, середовище .venv/, кеш __pycache__/ та службові каталоги IDE). "
        "Усі зміни розроблялися в окремих feature-гілках від develop з подальшим злиттям через Pull Request:",
    )
    add_bullet(doc, "feature/etl-setup — налаштування SparkSession, схеми StructType, read_data()/write_data() та тестовий DataFrame;")
    add_bullet(doc, "feature/tasks-1-3 — реалізація й запуск ETL-завдань 1–3;")
    add_bullet(doc, "feature/tasks-4-6 — реалізація завдань 4–6, оптимізація join та віконні функції;")
    add_bullet(doc, "feature/tasks-7-8 — віконні функції для рейтингу по десятиліттях та жанрах (split + explode);")
    add_bullet(doc, "feature/visualization-and-report — побудова графіків (dpi=250) та підготовка фінального звіту.")

    # 2. Середовище та вхідні дані
    add_heading_1(doc, "2. Вхідні дані та налаштування середовища")
    add_body(
        doc,
        "Обробка виконувалася локально на ОС Windows 64-bit (16 логічних ядер CPU, 15,24 ГБ RAM) "
        "у віртуальному середовищі Python 3.14.6 з використанням PySpark 4.3.0 та OpenJDK 17.0.20.1 LTS. "
        "Для запобігання помилкам нестачі пам'яті під час з'єднання великих таблиць параметру "
        "spark.driver.memory задано значення 5g, а кількість shuffle-партицій обмежено до 32 з "
        "увімкненим адаптивним плануванням (spark.sql.adaptive.enabled=true).",
    )
    add_body(
        doc,
        "Під час перевірки запису на Windows з'ясувалося, що стандартний метод df.write.csv() "
        "потребує бінарного файла winutils.exe (змінна HADOOP_HOME). Оскільки середовище не містило "
        "Hadoop-утиліт для Windows, у функцію write_data() додано автоматичний резервний механізм "
        "потокового запису через df.toLocalIterator(). Він вивантажує дані з JVM по одній партиції "
        "без запуску окремих Python worker-процесів і записує результат у форматі TSV (UTF-8).",
    )

    add_table(
        doc,
        ["Файл набору даних IMDb", "Розмір архіву (байт)", "Призначення в конвеєрі"],
        [
            ["name.basics.tsv.gz", "313 922 720 (~299,4 МБ)", "Персоналії, роки народження та професії (завдання 2, 4)"],
            ["title.akas.tsv.gz", "526 390 843 (~502,0 МБ)", "Регіональні та оригінальні назви (завдання 1, 3–8)"],
            ["title.basics.tsv.gz", "231 581 241 (~220,9 МБ)", "Тип твору, тривалість, жанри, ознака adult (завдання 3, 5, 7, 8)"],
            ["title.crew.tsv.gz", "84 458 881 (~80,5 МБ)", "Режисери та сценаристи (довідковий файл бази IMDb)"],
            ["title.episode.tsv.gz", "55 786 190 (~53,2 МБ)", "Зв'язок епізодів із серіалами та нумерація (завдання 6)"],
            ["title.principals.tsv.gz", "793 858 084 (~757,1 МБ)", "Участь акторів і персонажі (завдання 4)"],
            ["title.ratings.tsv.gz", "8 791 444 (~8,4 МБ)", "Середній рейтинг та кількість голосів (завдання 7, 8)"],
        ],
        caption="Таблиця 1 — Перелік вхідних файлів IMDb у каталозі imdb-data/",
    )

    # 3. Базовий ETL та тестовий запуск
    add_heading_1(doc, "3. Базовий ETL-модуль і перевірка роботи Spark")
    add_body(
        doc,
        "У модулі src/etl_core.py описано явні схеми StructType для всіх семи таблиць IMDb, "
        "універсальну функцію читання read_data() (з розділювачем табуляції та заміною маркера \\N на None) "
        "і функцію запису write_data(). Для перевірки запуску Spark сформовано тестовий DataFrame з трьох рядків:",
    )
    add_table(
        doc,
        ["id", "title", "year"],
        [
            ["1", "Тіні забутих предків", "1965"],
            ["2", "Земля", "1930"],
            ["3", "Памфір", "2022"],
        ],
        caption="Таблиця 2 — Вивід тестового DataFrame (метод .show(truncate=False))",
    )
    add_code_block(
        doc,
        "Лістинг 1 — Код базового модуля src/etl_core.py",
        (SRC_DIR / "etl_core.py").read_text(encoding="utf-8"),
    )

    # 4. Результати ETL-завдань 1-8
    add_heading_1(doc, "4. Реалізація та результати ETL-завдань 1–8")

    add_heading_2(doc, "4.1. Завдання 1–3 (фільтрація та базове з'єднання таблиць)")
    add_body(
        doc,
        "У завданні 1 відібрано всі назви творів із регіоном 'UA' з таблиці title.akas.tsv.gz: "
        "отримано 37 626 записів (34 730 унікальних назв). У завданні 2 з name.basics.tsv.gz вибрано "
        "діячів кіно, народжених у 1801–1900 роках — знайдено 44 316 осіб. У завданні 3 відфільтровано "
        "повнометражні фільми (titleType == 'movie') тривалістю понад 120 хвилин та з'єднано з їхніми "
        "оригінальними назвами (isOriginalTitle == 1) без дублікатів за titleId — отримано 46 153 стрічки.",
    )
    add_table(
        doc,
        ["title_in_Ukrainian"],
        [
            ["Карменсіта"],
            ["Бідний П'єро"],
            ["Ковальська сцена"],
            ["Корбетт та Кортні перед кінематографом"],
            ["Чхання Фреда Отта"],
        ],
        caption="Таблиця 3 — Перші 5 рядків результату Завдання 1 (усього 37 626 записів)",
    )
    add_table(
        doc,
        ["person_name", "birth_year", "primary_profession"],
        [
            ["Fred Astaire", "1899", "actor,miscellaneous,producer"],
            ["Humphrey Bogart", "1899", "actor,producer,miscellaneous"],
            ["James Cagney", "1899", "actor,director,producer"],
            ["Alfred Hitchcock", "1899", "director,producer,writer"],
            ["Buster Keaton", "1895", "actor,writer,director"],
        ],
        caption="Таблиця 4 — Перші 5 рядків результату Завдання 2 (усього 44 316 записів)",
    )
    add_table(
        doc,
        ["title_original", "duration_in_minutes"],
        [
            ["Lucille Love: The Girl of Mystery", "300"],
            ["A Daughter of the Gods", "180"],
            ["Os Fidalgos da Casa Mourisca", "206"],
            ["Pirate Gold", "200"],
            ["A Woman in Grey", "235"],
        ],
        caption="Таблиця 5 — Перші 5 рядків результату Завдання 3 (усього 46 153 записи)",
    )
    add_code_block(
        doc,
        "Лістинг 2 — Реалізація завдань 1–3 (src/tasks_1_3.py)",
        (SRC_DIR / "tasks_1_3.py").read_text(encoding="utf-8"),
    )

    add_heading_2(doc, "4.2. Завдання 4–6 (масштабні join, агрегація та віконні функції)")
    add_body(
        doc,
        "У завданні 4 виконувалося з'єднання трьох найбільших файлів бази: title.principals.tsv.gz "
        "(757 МБ), name.basics.tsv.gz та title.akas.tsv.gz. Попередня фільтрація за категоріями "
        "'actor'/'actress' і непустим полем characters, парсинг JSON-масиву персонажів засобами "
        "F.from_json + F.concat_ws (без повільних Python UDF) та репартиціонування по 32 партиціях "
        "дали змогу сформувати підсумкову вибірку обсягом 33 941 213 записів (1,63 ГБ).",
    )
    add_body(
        doc,
        "У завданні 5 під час першої спроби виклик .distinct() на повній таблиці title.akas.tsv.gz "
        "в одному потоці призвів до OutOfMemoryError (спроба виділити сторінку 760 МБ під хеш-таблицю). "
        "Проблему вирішено перенесенням фільтрації на бік малої таблиці isAdult == 1 та застосуванням "
        "broadcast(adult_titles) у join, після чого підраховано countDistinct('tconst') за регіонами. "
        "У завданні 6 для топ-50 серіалів використано віконну функцію Window.partitionBy('parentTconst') "
        "з одночасним обчисленням F.count('episode_tconst'), F.max('episodeNumber') та F.row_number() == 1.",
    )
    add_table(
        doc,
        ["actor_name", "category", "title_name", "character_name"],
        [
            ["Charles Kayser", "actor", "Blacksmith Scene", "Blacksmith"],
            ["John Ott", "actor", "Blacksmith Scene", "Assistant"],
            ["Georges Méliès", "actor", "Dessinateur: Von Bismark", "Lightening Sketch Artist"],
            ["Ferdinand Zecca", "actor", "Les aventures d'un voyageur trop pressé", "Traveler"],
            ["Dorothy Smith", "actress", "Dorothy's Dream", "Dorothy"],
        ],
        caption="Таблиця 6 — Перші 5 рядків результату Завдання 4 (усього 33 941 213 записів)",
    )
    add_table(
        doc,
        ["region", "adult_titles_count"],
        [
            ["US", "115689"],
            ["DE", "19382"],
            ["JP", "15690"],
            ["FR", "8191"],
            ["ES", "7577"],
        ],
        caption="Таблиця 7 — Перші 5 рядків результату Завдання 5 (збережено топ-100 регіонів)",
    )
    add_table(
        doc,
        ["parentTconst", "series_title", "episodes_count", "max_episode_number"],
        [
            ["tt5955216", "WCSH 6 News", "26633", "NULL"],
            ["tt50463801", "KGMB News 9", "21691", "NULL"],
            ["tt44121983", "KITV News4", "21673", "NULL"],
            ["tt12164062", "NRK Nyheter", "18593", "1"],
            ["tt0244343", "Eyewitness News", "17972", "NULL"],
        ],
        caption="Таблиця 8 — Перші 5 рядків результату Завдання 6 (збережено топ-50 серіалів)",
    )
    add_code_block(
        doc,
        "Лістинг 3 — Реалізація завдань 4–6 (src/tasks_4_6.py)",
        (SRC_DIR / "tasks_4_6.py").read_text(encoding="utf-8"),
    )

    add_heading_2(doc, "4.3. Завдання 7–8 (віконні функції за десятиліттями та жанрами)")
    add_body(
        doc,
        "У завданні 7 для кожного фільму (titleType == 'movie', isAdult == 0) обчислено десятиліття "
        "(floor(startYear / 10) * 10), після чого через Window.partitionBy('Decade').orderBy("
        "averageRating.desc(), numVotes.desc()) та row_number() <= 10 відібрано по 10 фільмів для "
        "14 десятиліть (1890–2020) — усього 140 записів. У завданні 8 колонку genres розбито за комою "
        "через F.split та F.explode на окремі жанри; щоб до топу потрапляли справді популярні фільми й "
        "серіали, а не випадкові записи з кількома оцінками, застосовано поріг numVotes >= 1000. "
        "У підсумку отримано 270 позицій (по 10 лідерів для кожного з 27 жанрів).",
    )
    add_table(
        doc,
        ["title", "Decade", "averageRating", "numVotes"],
        [
            ["Sohla: Celebration Under the Grey Sky", "2020", "10.0", "1263"],
            ["Signal at 11:30", "2020", "10.0", "977"],
            ["Sweater", "2020", "10.0", "163"],
            ["Sexto Presagio", "2020", "10.0", "71"],
            ["Beyaz Kitaya Yolculuk", "2020", "10.0", "31"],
        ],
        caption="Таблиця 9 — Перші 5 рядків результату Завдання 7 (усього 140 записів)",
    )
    add_table(
        doc,
        ["genre", "title", "titleType", "startYear", "averageRating", "numVotes", "rank_in_genre"],
        [
            ["Action", "I Thought You'd Never Shut Up", "tvEpisode", "2025", "9.9", "101298", "1"],
            ["Action", "Don't Do Anything Rash", "tvEpisode", "2026", "9.9", "53615", "2"],
            ["Action", "End of the Prologue", "tvEpisode", "2019", "9.9", "47348", "3"],
            ["Action", "Sozin's Comet, Part 4: Avatar Aang", "tvEpisode", "2008", "9.9", "30286", "4"],
            ["Action", "Victory and Death", "tvEpisode", "2020", "9.9", "25790", "5"],
        ],
        caption="Таблиця 10 — Перші 5 рядків результату Завдання 8 (усього 270 записів)",
    )
    add_code_block(
        doc,
        "Лістинг 4 — Реалізація завдань 7–8 (src/tasks_7_8.py)",
        (SRC_DIR / "tasks_7_8.py").read_text(encoding="utf-8"),
    )

    # 5. Візуалізація результатів
    add_heading_1(doc, "5. Візуалізація та аналіз отриманих результатів")
    add_body(
        doc,
        "На основі збережених у imdb-results/ таблиць за допомогою бібліотек matplotlib та seaborn "
        "(скрипт src/visualize.py) побудовано 7 графіків із роздільною здатністю 250 dpi.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig1_task2_birth_years.png",
        "Рисунок 1 — Розподіл діячів кіно, народжених у XIX столітті (1801–1900), за десятиліттями",
    )
    add_body(
        doc,
        "На рисунку 1 чітко простежується експоненційне зростання кількості осіб у базі IMDb "
        "від 176 осіб (1801–1810) до 18 148 осіб (1891–1900). Це пояснюється тим, що покоління "
        "кінця XIX століття активно працювало у кіноіндустрії 1910–1940-х років, коли реєстрація "
        "титрів стала масовою.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig2_task3_long_movies.png",
        "Рисунок 2 — Розподіл тривалості повнометражних фільмів понад 2 години та топ-10 рекордсменів",
    )
    add_body(
        doc,
        "Серед 46 153 фільмів тривалістю понад 120 хвилин медіана становить 137 хвилин, а середнє — "
        "151,7 хвилини (рис. 2). Більшість стрічок зосереджена в межах 121–180 хвилин, тоді як у "
        "топ-10 потрапили експериментальні арт-проєкти на кшталт Logistics (51 420 хв або ~857 год) "
        "та Ambiancé (43 200 хв або 720 год).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig3_task4_actors_summary.png",
        "Рисунок 3 — Статистика акторських ролей IMDb за категоріями та топ-10 виконавців",
    )
    add_body(
        doc,
        "Із 33 941 213 записів завдання 4 на категорію actor припадає 19 615 113 ролей (57,8%), "
        "а на actress — 14 326 100 ролей (42,2%). Лідерами за кількістю ролей у вибірці стали "
        "актори озвучування та багаторічних телешоу (рис. 3), зокрема Kenjirô Ishimaru (10 939), "
        "Vic Sotto (10 850) та Tito Sotto (9 992).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig4_task5_adult_regions.png",
        "Рисунок 4 — Топ-20 регіонів за кількістю творів категорії «adult»",
    )
    add_body(
        doc,
        "У рейтингу регіонів за кількістю «дорослих» фільмів і серіалів (рис. 4) безумовним лідером є "
        "США (US — 115 689 творів), що майже в шість разів перевищує показник Німеччини (DE — 19 382) "
        "та Японії (JP — 15 690). Наступні позиції посідають Франція (8 191), Іспанія (7 577) та "
        "Велика Британія (7 176).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig5_task6_top_series_episodes.png",
        "Рисунок 5 — Топ-15 телевізійних серіалів за загальною кількістю епізодів",
    )
    add_body(
        doc,
        "Верхні рядки топ-50 серіалів за кількістю епізодів (рис. 5) займають щоденні регіональні "
        "новинні випуски (WCSH 6 News — 26 633, KGMB News 9 — 21 691, KITV News4 — 21 673), де "
        "поле episodeNumber у базі IMDb часто не заповнене. Слідом ідуть багаторічні мильні опери "
        "Days of Our Lives (15 523) та General Hospital (14 120).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig6_task7_decades_popularity.png",
        "Рисунок 6 — Динаміка середнього рейтингу та максимуму голосів у топ-10 фільмів за десятиліттями",
    )
    add_body(
        doc,
        "На рисунку 6 видно, що без нижнього порогу за кількістю голосів середній рейтинг топ-10 "
        "зростає до 9,94 (2010-ті) та 10,00 (2020-ті) за рахунок нішевих стрічок із 31–1 263 голосами. "
        "Водночас у 1970-х (до 2 276 162 голосів) і 1990-х (до 3 270 990 голосів) у топі присутня "
        "світова кінокласика з мільйонною аудиторією.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig7_task8_genres_analysis.png",
        "Рисунок 7 — Середній рейтинг топ-10 творів за 27 жанрами та структура типів творів",
    )
    add_body(
        doc,
        "За умови фільтрації numVotes >= 1000 найвищий середній рейтинг першої десятки мають жанри "
        "Drama (9,91), Animation (9,90), Action (9,90) і Adventure (9,90), тоді як Film-Noir (8,06) "
        "замикає перелік через обмежену кількість сучасних релізів цього класичного стилю (рис. 7). "
        "При цьому 75,6% усіх позицій (204 із 270) складають окремі епізоди серіалів (tvEpisode).",
    )

    add_code_block(
        doc,
        "Лістинг 5 — Скрипт візуалізації результатів (src/visualize.py)",
        (SRC_DIR / "visualize.py").read_text(encoding="utf-8"),
    )

    # 6. Висновки
    add_heading_1(doc, "6. Висновки")
    add_body(
        doc,
        "У ході виконання лабораторної роботи № 4 було розроблено та перевірено на реальних наборах "
        "даних IMDb (загальним обсягом ~1,92 ГБ у стиснутих архівах) повноцінний ETL-конвеєр на PySpark 4.3.0. "
        "Робота організована за моделлю Git Flow у публічному репозиторії GitHub із чітким розділенням "
        "на основні гілки main і develop та ізольовані feature-гілки.",
    )
    add_body(
        doc,
        "Практичні експерименти показали, що при роботі з великими файлами на локальній машині "
        "вирішальне значення має порядок операцій у DAG-графі. Перенесення фільтрації до join, "
        "використання broadcast() для малих довідників, відмова від Python UDF на користь нативних "
        "SQL-функцій (F.from_json, F.split, F.explode) та репартиціонування дозволили уникнути "
        "переповнення пам'яті Java Heap і успішно звести таблицю обсягом 33,94 млн рядків. "
        "Застосування віконних функцій Window.partitionBy у поєднанні з F.row_number(), F.max() "
        "та F.count() дало можливість гнучко будувати рейтинги топ-N у межах серіалів, десятиліть "
        "та жанрів без втрати деталізації рядків.",
    )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(REPORT_PATH))
    print(f"Звіт успішно збережено: {REPORT_PATH}")


if __name__ == "__main__":
    main()
