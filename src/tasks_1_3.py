"""
Реалізація ETL-завдань 1–3 (фільтрація та базове з'єднання таблиць IMDb).
"""

from pyspark.sql import DataFrame, SparkSession
import pyspark.sql.functions as F

from etl_core import (
    SCHEMA_NAME_BASICS,
    SCHEMA_TITLE_AKAS,
    SCHEMA_TITLE_BASICS,
    create_spark_session,
    read_data,
    write_data,
)


def run_task_1(spark: SparkSession) -> DataFrame:
    """
    Завдання 1: Отримати всі назви фільмів/серіалів тощо,
    які доступні українською мовою (фільтрація за регіоном 'UA').
    """
    print("\n=== Завдання 1: Назви творів у регіоні 'UA' ===")
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    result_t1 = (
        akas_df
        .where(F.col("region") == "UA")
        .filter(F.col("title").isNotNull())
        .select(F.col("title").alias("title_in_Ukrainian"))
    )

    result_t1.show(5, truncate=False)
    total_rows = result_t1.count()
    print(f"Усього знайдено записів (Завдання 1): {total_rows}")
    write_data(result_t1, "task1_ukrainian_titles")
    return result_t1


def run_task_2(spark: SparkSession) -> DataFrame:
    """
    Завдання 2: Отримати список імен людей, які народилися у XIX столітті (1801–1900 роки).
    """
    print("\n=== Завдання 2: Люди, народжені у XIX столітті (1801–1900) ===")
    names_df = read_data(spark, "name.basics.tsv.gz", SCHEMA_NAME_BASICS)

    result_t2 = (
        names_df
        .filter((F.col("birthYear") >= 1801) & (F.col("birthYear") <= 1900))
        .filter(F.col("primaryName").isNotNull())
        .select(
            F.col("primaryName").alias("person_name"),
            F.col("birthYear").alias("birth_year"),
            F.col("primaryProfession").alias("primary_profession"),
        )
    )

    result_t2.show(5, truncate=False)
    total_rows = result_t2.count()
    print(f"Усього знайдено записів (Завдання 2): {total_rows}")
    write_data(result_t2, "task2_19th_century_names")
    return result_t2


def run_task_3(spark: SparkSession) -> DataFrame:
    """
    Завдання 3: Отримати назви всіх фільмів, які тривають більше 2 годин (> 120 хв).
    """
    print("\n=== Завдання 3: Фільми тривалістю понад 2 години (> 120 хв) ===")
    basics_df = read_data(spark, "title.basics.tsv.gz", SCHEMA_TITLE_BASICS)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    # Відбираємо лише повнометражні фільми тривалістю понад 120 хвилин
    long_movies = (
        basics_df
        .filter(F.col("titleType") == "movie")
        .filter(F.col("runtimeMinutes") > 120)
        .select("tconst", "runtimeMinutes")
    )

    # Оригінальні назви з title.akas (без дублювання за titleId)
    original_titles = (
        akas_df
        .filter(F.col("isOriginalTitle") == 1)
        .filter(F.col("title").isNotNull())
        .select("titleId", "title")
        .dropDuplicates(["titleId"])
    )

    result_t3 = (
        long_movies
        .join(original_titles, long_movies["tconst"] == original_titles["titleId"], "inner")
        .select(
            F.col("title").alias("title_original"),
            F.col("runtimeMinutes").alias("duration_in_minutes"),
        )
    )

    result_t3.show(5, truncate=False)
    total_rows = result_t3.count()
    print(f"Усього знайдено записів (Завдання 3): {total_rows}")
    write_data(result_t3, "task3_long_movies")
    return result_t3


if __name__ == "__main__":
    spark_session = create_spark_session("IMDb_Lab4_Tasks_1_3", driver_memory="4g")
    try:
        run_task_1(spark_session)
        run_task_2(spark_session)
        run_task_3(spark_session)
    finally:
        spark_session.stop()
