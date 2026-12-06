"""
Генератор фінального звіту з лабораторної роботи №4 у форматі .docx.
Текст викладено послідовно від першої особи студента з консольною
верифiкацією кроків, графіками, кодом та обґрунтованими висновками.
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
SCREENSHOTS_DIR = BASE_DIR / "screenshots"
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

    # Поля сторінки за ДСТУ
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(14)

    build_title_page(doc)

    # 1. Мета роботи та організація проєкту
    add_heading_1(doc, "1. Мета роботи та підготовка робочого середовища")
    add_body(
        doc,
        "У цій лабораторній роботі я побудував ETL-конвеєр на Apache Spark (PySpark) для "
        "обробки відкритого набору даних IMDb. Головна задача — пройти повний цикл: від "
        "розгортання локального середовища та налаштування Git Flow до складних трансформацій "
        "з віконними функціями і побудови наочних графіків.",
    )
    add_body(
        doc,
        "Спочатку я перевірив стан ПК і підготовлені файли. На комп'ютері вже були встановлені "
        "Python 3.14.6, OpenJDK 17.0.20.1 LTS та Git 2.55.0 (загальний обсяг оперативної пам'яті — "
        "15,24 ГБ, логічних ядер CPU — 16). Усі 7 архівів IMDb формату .tsv.gz загальним розміром "
        "близько 1,92 ГБ я переніс у папку imdb-data/. Для ізоляції залежностей створив віртуальне "
        "середовище .venv і встановив туди pyspark 4.3.0 та seaborn 0.13.2.",
    )
    add_body(
        doc,
        "Контроль версій організував за схемою Git Flow у публічному репозиторії GitHub: "
        "https://github.com/HalbenRostislav/lab4_midz_Halben. У файлі .gitignore одразу виключив "
        "каталоги imdb-data/ та imdb-results/, файли *.tsv, *.gz, .venv/, __pycache__/, .idea/ "
        "та .ipynb_checkpoints/. Над кожною частиною роботи працював в окремій гілці від develop "
        "і зливав зміни через Pull Request:",
    )
    add_bullet(doc, "feature/etl-setup — базовий модуль SparkSession, схеми StructType, функції read_data() і write_data();")
    add_bullet(doc, "feature/tasks-1-3 — перші три завдання на фільтрацію та базове з'єднання;")
    add_bullet(doc, "feature/tasks-4-6 — завдання 4–6, оптимізація пам'яті для великих join та віконні функції;")
    add_bullet(doc, "feature/tasks-7-8 — топ-10 по десятиліттях і жанрах із розбиттям split + explode;")
    add_bullet(doc, "feature/visualization-and-report — скрипт візуалізації, PNG-графіки, скріншоти та звіт.")

    add_figure(
        doc,
        SCREENSHOTS_DIR / "console_env_and_git.png",
        "Рисунок 1 — Перевірка версій ПЗ, вмісту imdb-data/ та історія гілок Git Flow",
    )

    add_table(
        doc,
        ["Файл бази IMDb", "Розмір архіву", "Де використовується"],
        [
            ["name.basics.tsv.gz", "313 922 720 байт (~299,4 МБ)", "Імена людей, роки народження, професії (завдання 2, 4)"],
            ["title.akas.tsv.gz", "526 390 843 байт (~502,0 МБ)", "Регіональні та оригінальні назви (завдання 1, 3–8)"],
            ["title.basics.tsv.gz", "231 581 241 байт (~220,9 МБ)", "Тип, тривалість, жанри, ознака adult (завдання 3, 5, 7, 8)"],
            ["title.crew.tsv.gz", "84 458 881 байт (~80,5 МБ)", "Дані про режисерів і сценаристів"],
            ["title.episode.tsv.gz", "55 786 190 байт (~53,2 МБ)", "Епізоди серіалів та їхня нумерація (завдання 6)"],
            ["title.principals.tsv.gz", "793 858 084 байт (~757,1 МБ)", "Акторський склад і персонажі (завдання 4)"],
            ["title.ratings.tsv.gz", "8 791 444 байт (~8,4 МБ)", "Рейтинги та кількість голосів (завдання 7, 8)"],
        ],
        caption="Таблиця 1 — Перелік вхідних файлів IMDb у каталозі imdb-data/",
    )

    # 2. Налаштування Spark та базового ETL
    add_heading_1(doc, "2. Налаштування Spark та базового ETL-модуля")
    add_body(
        doc,
        "У файлі src/etl_core.py я описав сім явних StructType-схем для файлів IMDb, "
        "конфігурацію SparkSession і дві базові функції: read_data() та write_data(). "
        "Функція read_data() відкриває TSV-архіви з розділювачем \\t, виставляє quote='' "
        "(щоб непарні лапки в назвах фільмів не ламали розбір рядків) і замінює маркери \\N на None.",
    )
    add_body(
        doc,
        "Коли я запустив перший тест на трьох рядках (фільми «Тіні забутих предків», «Земля» "
        "та «Памфір»), сам Spark 4.3.0 піднявся нормально і показав таблицю через .show(). Але "
        "на етапі запису df.write.csv() впала помилка Hadoop через відсутність winutils.exe на Windows "
        "(HADOOP_HOME and hadoop.home.dir are unset). Також спроба писати через mapPartitions "
        "падала через аварійний вихід Python worker-процесів на Windows + Python 3.14. Тому у "
        "write_data() я додав резервну гілку: якщо стандартний запис падає через відсутній winutils.exe, "
        "функція забирає рядки потоково через df.toLocalIterator() (по одній партиції з JVM) і пише "
        "TSV у imdb-results/<task_name>/part-00000.tsv. Перевірка на 1 739 765 рядках title.ratings.tsv.gz "
        "пройшла без жодних збоїв за 12,64 секунди.",
    )

    add_table(
        doc,
        ["id", "title", "year"],
        [
            ["1", "Тіні забутих предків", "1965"],
            ["2", "Земля", "1930"],
            ["3", "Памфір", "2022"],
        ],
        caption="Таблиця 2 — Тестовий DataFrame для перевірки запуску Spark",
    )

    add_code_block(
        doc,
        "Лістинг 1 — Код базового ETL-модуля (src/etl_core.py)",
        (SRC_DIR / "etl_core.py").read_text(encoding="utf-8"),
    )

    # 3. Виконання 8 завдань
    add_heading_1(doc, "3. Послідовність виконання завдань 1–8")

    add_heading_2(doc, "3.1. Група завдань 1–3 (гілка feature/tasks-1-3)")
    add_body(
        doc,
        "Першу трійку завдань я виніс у модуль src/tasks_1_3.py. У завданні 1 відфільтрував "
        "title.akas.tsv.gz за умовою region == 'UA' і отримав 37 626 записів (із них 34 730 "
        "унікальних назв українською мовою). У завданні 2 вибрав із name.basics.tsv.gz людей, "
        "народжених між 1801 та 1900 роками — у вибірку потрапили 44 316 осіб. У завданні 3 "
        "відібрав повнометражні фільми (titleType == 'movie') із тривалістю понад 120 хвилин "
        "і приєднав оригінальні назви з title.akas (isOriginalTitle == 1, без дублікатів за titleId). "
        "У підсумку вийшло 46 153 фільми.",
    )

    add_figure(
        doc,
        SCREENSHOTS_DIR / "console_smoke_and_t1_3.png",
        "Рисунок 2 — Консольний вивід тестового DataFrame та результатів завдань 1–3",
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

    add_heading_2(doc, "3.2. Група завдань 4–6 (гілка feature/tasks-4-6)")
    add_body(
        doc,
        "Ця група виявилася найважчою за ресурсами. Спершу під час запуску завдання 5 я спіймав "
        "java.lang.OutOfMemoryError: Java heap space. Причина полягала в тому, що я викликав "
        ".distinct() на всій таблиці title.akas.tsv.gz ще до з'єднання, і Spark намагався в одному "
        "потоці виділити сторінку пам'яті на 760 МБ під хеш-таблицю. Щоб це виправити, я підняв "
        "spark.driver.memory до 5g, обмежив spark.sql.shuffle.partitions до 32, прибрав попередній "
        ".distinct() із title.akas і застосував F.broadcast(adult_titles) для малої таблиці фільмів "
        "isAdult == 1. Після цього завдання 5 відпрацювало швидко й записало топ-100 регіонів.",
    )
    add_body(
        doc,
        "У завданні 6 я з'єднав title.episode.tsv.gz із оригінальними назвами серіалів і застосував "
        "віконну функцію Window.partitionBy('parentTconst'). В межах кожного вікна рахував одночасно "
        "і загальну кількість епізодів (F.count), і максимальний номер епізоду (F.max), а через "
        "F.row_number() == 1 залишив по одному рядку на серіал перед відбором топ-50. Таке поєднання "
        "виявилося дуже корисним: у щоденних новинних передачах на кшталт WCSH 6 News номер епізоду "
        "в базі часто має значення NULL, але F.count усе одно порахував точні 26 633 випуски.",
    )
    add_body(
        doc,
        "У завданні 4 поєднувалися три таблиці, серед яких title.principals.tsv.gz (757 МБ). "
        "Я одразу відфільтрував ролі ('actor', 'actress') із непустим полем characters, очистив "
        "JSON-масиви персонажів вбудованими функціями F.from_json та F.concat_ws і зробив "
        "репартиціонування за ключами з'єднання. Щоб не ганяти гігантський 3-табличний join двічі "
        "(окремо для .show(5) і окремо для запису), перші 5 рядків вивів прямо під час єдиного "
        "проходу запису. Загалом у файл збереглося 33 941 213 рядків (близько 1,63 ГБ).",
    )

    add_figure(
        doc,
        SCREENSHOTS_DIR / "console_t4_6.png",
        "Рисунок 3 — Результати виконання завдань 4–6 у консолі",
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

    add_heading_2(doc, "3.3. Група завдань 7–8 (гілка feature/tasks-7-8)")
    add_body(
        doc,
        "У завданнях 7 і 8 я спершу об'єднав title.basics.tsv.gz із title.ratings.tsv.gz, "
        "щоб отримати компактний набір даних для broadcast-з'єднання з title.akas.tsv.gz. "
        "У завданні 7 розрахував десятиліття за формулою floor(startYear / 10) * 10 і через "
        "віконну функцію Window.partitionBy('Decade').orderBy(averageRating.desc(), numVotes.desc()) "
        "із row_number() <= 10 відібрав по 10 фільмів для кожного з 14 десятиліть (1890–2020) — "
        "разом 140 рядків.",
    )
    add_body(
        doc,
        "У завданні 8 поле genres, де жанри записані через кому, розгорнув функціями F.split та "
        "F.explode. Щоб у топ-10 не потрапляли випадкові маловідомі роботи з оцінкою 10.0 при кількох "
        "голосах, я додав поріг numVotes >= 1000. Вікно Window.partitionBy('genre') відібрало по 10 "
        "найкращих фільмів і серіалів для всіх 27 жанрів (разом 270 записів).",
    )

    add_figure(
        doc,
        SCREENSHOTS_DIR / "console_t7_8.png",
        "Рисунок 4 — Виконання завдань 7–8 та перевірка підсумкових файлів у imdb-results/",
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

    # 4. Візуалізація результатів
    add_heading_1(doc, "4. Візуалізація та аналіз даних")
    add_body(
        doc,
        "За збереженими результатами в imdb-results/ я написав скрипт src/visualize.py, який "
        "будує 7 діаграм у форматі PNG (250 dpi). Після генерації я переглянув кожне зображення; "
        "на останньому графіку (fig7_task8_genres_analysis.png) спершу обрізався правий заголовок, "
        "тому я скоротив його та перевірив PNG повторно.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig1_task2_birth_years.png",
        "Рисунок 5 — Розподіл діячів кіно IMDb, народжених у XIX ст. (1801–1900), за десятиліттями",
    )
    add_body(
        doc,
        "На рисунку 5 видно стрімке зростання кількості записів ближче до кінця XIX століття: "
        "від 176 осіб у 1801–1810 роках до 18 148 осіб у 1891–1900 роках. Це люди, чия активна "
        "кінокар'єра припала якраз на епоху німого та раннього звукового кіно 1910–1940-х років.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig2_task3_long_movies.png",
        "Рисунок 6 — Розподіл тривалості повнометражних фільмів понад 2 години та топ-10 рекордсменів",
    )
    add_body(
        doc,
        "З 46 153 фільмів тривалістю понад 120 хвилин медіанна довжина становить 137 хвилин, а середня — "
        "151,7 хвилини (рис. 6). Майже вся основна маса лежить у проміжку 121–180 хвилин, але окремий "
        "хвіст утворюють експериментальні арт-роботи на кшталт Logistics (51 420 хв, близько 857 год) "
        "та Ambiancé (43 200 хв, або 720 год).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig3_task4_actors_summary.png",
        "Рисунок 7 — Статистика акторських ролей IMDb за категорією та топ-10 виконавців",
    )
    add_body(
        doc,
        "Серед 33 941 213 ролей, отриманих у завданні 4, чоловічі ролі (actor) складають 19 615 113 "
        "записів (57,8%), а жіночі (actress) — 14 326 100 (42,2%). Найбільшу кількість появ мають "
        "актори озвучування та багаторічних щоденних програм (рис. 7): Kenjirô Ishimaru (10 939 ролей), "
        "Vic Sotto (10 850) і Tito Sotto (9 992).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig4_task5_adult_regions.png",
        "Рисунок 8 — Топ-20 регіонів за кількістю фільмів/серіалів категорії «adult»",
    )
    add_body(
        doc,
        "За кількістю творів категорії adult з великим відривом лідирують США (US — 115 689 записів). "
        "Друге й третє місця займають Німеччина (DE — 19 382) та Японія (JP — 15 690), далі йдуть "
        "Франція (8 191), Іспанія (7 577) та Велика Британія (7 176).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig5_task6_top_series_episodes.png",
        "Рисунок 9 — Топ-15 телевізійних серіалів за загальною кількістю епізодів",
    )
    add_body(
        doc,
        "Першу п'ятірку за кількістю епізодів формують щоденні регіональні випуски новин на чолі з "
        "WCSH 6 News (26 633 епізоди) та KGMB News 9 (21 691), а серед художніх серіалів найдовшими "
        "виявилися мильні опери Days of Our Lives (15 523), General Hospital (14 120) та "
        "The Young and the Restless (13 574).",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig6_task7_decades_popularity.png",
        "Рисунок 10 — Динаміка рейтингу та максимальної кількості голосів у топ-10 фільмів по десятиліттях",
    )
    add_body(
        doc,
        "На рисунку 10 добре видно ефект відсутності порогу за кількістю голосів у завданні 7: "
        "у 2010-х та 2020-х роках середній рейтинг першої десятки виходить на 9,94 і 10,00 за рахунок "
        "локальних фільмів із 31–1 263 голосами. Натомість у 1970-х (максимум 2 276 162 голоси) та "
        "1990-х (3 270 990 голосів) на верхніх позиціях тримаються світові кінохіти з мільйонною аудиторією.",
    )

    add_figure(
        doc,
        FIGURES_DIR / "fig7_task8_genres_analysis.png",
        "Рисунок 11 — Середній рейтинг топ-10 творів за 27 жанрами та розподіл типів творів",
    )
    add_body(
        doc,
        "Коли я в завданні 8 відсік малопопулярні позиції порогом numVotes >= 1000, лідерами "
        "середнього рейтингу топ-10 стали Drama (9,91), Animation, Action та Adventure (по 9,90), "
        "а найнижчим виявився класичний жанр Film-Noir (8,06). При цьому 75,6% усіх позицій (204 з 270) "
        "займають окремі культові епізоди серіалів (tvEpisode), тоді як на повнометражні фільми "
        "та цілі серіали припадає по 20 позицій (по 7,4%).",
    )

    add_code_block(
        doc,
        "Лістинг 5 — Скрипт побудови візуалізацій (src/visualize.py)",
        (SRC_DIR / "visualize.py").read_text(encoding="utf-8"),
    )

    # 5. Висновки
    add_heading_1(doc, "5. Висновки")
    add_body(
        doc,
        "У результаті виконання роботи я на практиці перевірив повний цикл побудови ETL-конвеєра "
        "на PySpark 4.3.0 на реальній базі IMDb обсягом ~1,92 ГБ у стиснутому вигляді. Робота в Git Flow "
        "з окремими feature-гілками для кожного етапу і Pull Request-ами у develop та main допомогла "
        "зберігати історію змін чистою, а .gitignore надійно захистив репозиторій від потрапляння "
        "гігабайтних вихідних і вхідних TSV-файлів.",
    )
    add_body(
        doc,
        "Головний технічний досвід цієї лабораторної — оптимізація плану виконання Spark під обмежену "
        "пам'ять локальної машини. Перенесення фільтрів перед join, заміна попереднього distinct() "
        "на broadcast() для малих довідників, парсинг JSON без Python UDF і потоковий запис через "
        "toLocalIterator() на Windows без winutils.exe дозволили без збоїв обробити навіть найбільшу "
        "зв'язку з 33 941 213 акторських ролей. А віконні функції Window.partitionBy у поєднанні "
        "з row_number(), max(), count() та розгортанням масивів через split/explode виявилися зручним "
        "інструментом для побудови групових рейтингів без втрати деталей рядків.",
    )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(REPORT_PATH))
    print(f"Звіт успішно оновлено: {REPORT_PATH}")


if __name__ == "__main__":
    main()
