"""
Реалізація ETL-завдань 4–6:
- Завдання 4: актори/акторки, назви творів та зіграні персонажі;
- Завдання 5: топ-100 регіонів за кількістю adult-творів;
- Завдання 6: топ-50 ТВ-серіалів за кількістю епізодів (з віконними функціями).
"""

from pyspark.sql import DataFrame, SparkSession, Window
import pyspark.sql.functions as F
import pyspark.sql.types as T

from etl_core import (
    SCHEMA_NAME_BASICS,
    SCHEMA_TITLE_AKAS,
    SCHEMA_TITLE_BASICS,
    SCHEMA_TITLE_EPISODE,
    SCHEMA_TITLE_PRINCIPALS,
    create_spark_session,
    read_data,
    write_data,
)


def run_task_5(spark: SparkSession) -> DataFrame:
    """
    Завдання 5: Отримати інформацію про кількість 'дорослих' (adult)
    фільмів/серіалів за регіонами. Вивести топ-100 регіонів.
    """
    print("\n=== Завдання 5: Топ-100 регіонів за кількістю adult-творів ===", flush=True)
    basics_df = read_data(spark, "title.basics.tsv.gz", SCHEMA_TITLE_BASICS)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    adult_titles = (
        basics_df
        .filter(F.col("isAdult") == 1)
        .select("tconst")
    )

    akas_regions = (
        akas_df
        .filter(F.col("region").isNotNull())
        .select("titleId", "region")
    )

    # Broadcast невеликої таблиці adult_titles уникає великого shuffle на title.akas
    result_t5 = (
        akas_regions
        .join(F.broadcast(adult_titles), akas_regions["titleId"] == adult_titles["tconst"], how="inner")
        .groupBy("region")
        .agg(F.countDistinct("tconst").alias("adult_titles_count"))
        .orderBy(F.col("adult_titles_count").desc(), F.col("region").asc())
        .limit(100)
        .cache()
    )

    result_t5.show(5, truncate=False)
    write_data(result_t5, "task5_adult_by_region")
    result_t5.unpersist()
    return result_t5


def run_task_6(spark: SparkSession) -> DataFrame:
    """
    Завдання 6: Отримати кількість епізодів у кожному ТВ-серіалі.
    Вивести топ-50 серіалів з найбільшою кількістю епізодів
    (обов'язково з використанням віконних функцій).
    """
    print("\n=== Завдання 6: Топ-50 ТВ-серіалів за кількістю епізодів ===", flush=True)
    episode_df = read_data(spark, "title.episode.tsv.gz", SCHEMA_TITLE_EPISODE)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    original_series_titles = (
        akas_df
        .filter(F.col("isOriginalTitle") == 1)
        .filter(F.col("title").isNotNull())
        .select(F.col("titleId"), F.col("title").alias("series_title"))
        .repartition(32, "titleId")
        .dropDuplicates(["titleId"])
    )

    joined_episodes = (
        episode_df
        .filter(F.col("parentTconst").isNotNull())
        .repartition(32, "parentTconst")
        .join(
            original_series_titles,
            episode_df["parentTconst"] == original_series_titles["titleId"],
            how="inner",
        )
        .select(
            episode_df["tconst"].alias("episode_tconst"),
            episode_df["parentTconst"],
            original_series_titles["series_title"],
            episode_df["episodeNumber"],
        )
    )

    # Віконні специфікації в межах кожного серіалу (parentTconst)
    window_partition = Window.partitionBy("parentTconst")
    window_ordered = window_partition.orderBy(F.col("episodeNumber").desc_nulls_last())

    result_t6 = (
        joined_episodes
        .withColumn("episodes_count", F.count("episode_tconst").over(window_partition))
        .withColumn("max_episode_number", F.max("episodeNumber").over(window_partition))
        .withColumn("rank_in_series", F.row_number().over(window_ordered))
        .filter(F.col("rank_in_series") == 1)
        .select(
            "parentTconst",
            "series_title",
            "episodes_count",
            "max_episode_number",
        )
        .orderBy(F.col("episodes_count").desc(), F.col("max_episode_number").desc_nulls_last())
        .limit(50)
        .cache()
    )

    result_t6.show(5, truncate=False)
    write_data(result_t6, "task6_top50_series_episodes")
    result_t6.unpersist()
    return result_t6


def run_task_4(spark: SparkSession) -> DataFrame:
    """
    Завдання 4: Отримати імена людей, назви відповідних фільмів/серіалів
    та персонажів, яких вони зіграли (фільтрація за 'actor'/'actress').
    """
    print("\n=== Завдання 4: Актори/акторки, фільми та персонажі ===", flush=True)
    principals_df = read_data(spark, "title.principals.tsv.gz", SCHEMA_TITLE_PRINCIPALS)
    names_df = read_data(spark, "name.basics.tsv.gz", SCHEMA_NAME_BASICS)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    actors_principals = (
        principals_df
        .filter(F.col("category").isin("actor", "actress"))
        .filter(F.col("characters").isNotNull())
        .withColumn(
            "characters_array",
            F.from_json(F.col("characters"), T.ArrayType(T.StringType())),
        )
        .withColumn(
            "character_name",
            F.coalesce(
                F.when(
                    F.size(F.col("characters_array")) > 0,
                    F.concat_ws(", ", F.col("characters_array")),
                ),
                F.col("characters"),
            ),
        )
        .select("tconst", "nconst", "category", "character_name")
        .repartition(32, "nconst")
    )

    people_names = (
        names_df
        .filter(F.col("primaryName").isNotNull())
        .select("nconst", F.col("primaryName").alias("actor_name"))
        .repartition(32, "nconst")
    )

    original_titles = (
        akas_df
        .filter(F.col("isOriginalTitle") == 1)
        .filter(F.col("title").isNotNull())
        .select("titleId", F.col("title").alias("title_name"))
        .repartition(32, "titleId")
        .dropDuplicates(["titleId"])
    )

    result_t4 = (
        actors_principals
        .join(people_names, on="nconst", how="inner")
        .join(original_titles, actors_principals["tconst"] == original_titles["titleId"], how="inner")
        .select(
            "actor_name",
            "category",
            "title_name",
            "character_name",
        )
    )

    # Виводимо перші 5 рядків у процесі одного проходу запису
    write_data(result_t4, "task4_actors_characters", preview_rows=5)
    return result_t4


if __name__ == "__main__":
    spark_session = create_spark_session("IMDb_Lab4_Tasks_4_6", driver_memory="5g")
    try:
        run_task_5(spark_session)
        run_task_6(spark_session)
        run_task_4(spark_session)
    finally:
        spark_session.stop()
