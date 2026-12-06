"""
Реалізація ETL-завдань 7–8 із застосуванням віконних функцій:
- Завдання 7: топ-10 найпопулярніших фільмів за кожне десятиліття;
- Завдання 8: топ-10 найпопулярніших фільмів/серіалів за кожним жанром (split + explode).
"""

from pyspark.sql import DataFrame, SparkSession, Window
import pyspark.sql.functions as F
import pyspark.sql.types as T

from etl_core import (
    SCHEMA_TITLE_AKAS,
    SCHEMA_TITLE_BASICS,
    SCHEMA_TITLE_RATINGS,
    create_spark_session,
    read_data,
    write_data,
)


def run_task_7(spark: SparkSession) -> DataFrame:
    """
    Завдання 7: Отримати 10 назв найпопулярніших фільмів/серіалів тощо
    за кожне десятиліття (Window.partitionBy('Decade') + row_number).
    """
    print("\n=== Завдання 7: Топ-10 фільмів за кожне десятиліття ===", flush=True)
    basics_df = read_data(spark, "title.basics.tsv.gz", SCHEMA_TITLE_BASICS)
    ratings_df = read_data(spark, "title.ratings.tsv.gz", SCHEMA_TITLE_RATINGS)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    # Спочатку з'єднуємо basics і ratings, щоб сформувати компактний DataFrame для broadcast
    movies_rated = (
        basics_df
        .filter(F.col("titleType") == "movie")
        .filter(F.col("isAdult") == 0)
        .filter(F.col("startYear").isNotNull())
        .join(ratings_df, on="tconst", how="inner")
        .withColumn(
            "Decade",
            (F.floor(F.col("startYear") / 10) * 10).cast(T.IntegerType()),
        )
        .filter(F.col("Decade").isNotNull())
        .select("tconst", "Decade", "averageRating", "numVotes")
    )

    akas_original = (
        akas_df
        .filter(F.col("isOriginalTitle") == 1)
        .filter(F.col("title").isNotNull())
        .select("titleId", "title")
    )

    movies_info = (
        akas_original
        .join(F.broadcast(movies_rated), akas_original["titleId"] == movies_rated["tconst"], how="inner")
        .dropDuplicates(["tconst"])
        .select("title", "Decade", "averageRating", "numVotes")
    )

    window_spec_decade = (
        Window.partitionBy("Decade")
        .orderBy(F.col("averageRating").desc(), F.col("numVotes").desc())
    )

    result_t7 = (
        movies_info
        .withColumn("rank_in_decade", F.row_number().over(window_spec_decade))
        .filter(F.col("rank_in_decade") <= 10)
        .select("title", "Decade", "averageRating", "numVotes")
        .orderBy(F.col("Decade").desc(), F.col("averageRating").desc(), F.col("numVotes").desc())
        .cache()
    )

    result_t7.show(5, truncate=False)
    total_rows = result_t7.count()
    print(f"Усього знайдено записів (Завдання 7): {total_rows}", flush=True)
    write_data(result_t7, "task7_top10_by_decade")
    result_t7.unpersist()
    return result_t7


def run_task_8(spark: SparkSession) -> DataFrame:
    """
    Завдання 8: Отримати 10 назв найпопулярніших фільмів/серіалів тощо
    за кожним жанром (split + explode + Window.partitionBy('genre') + row_number).
    Для достовірності рейтингу застосовано поріг numVotes >= 1000.
    """
    print("\n=== Завдання 8: Топ-10 фільмів/серіалів за кожним жанром ===", flush=True)
    basics_df = read_data(spark, "title.basics.tsv.gz", SCHEMA_TITLE_BASICS)
    ratings_df = read_data(spark, "title.ratings.tsv.gz", SCHEMA_TITLE_RATINGS)
    akas_df = read_data(spark, "title.akas.tsv.gz", SCHEMA_TITLE_AKAS)

    popular_ratings = ratings_df.filter(F.col("numVotes") >= 1000)

    titles_rated = (
        basics_df
        .filter(F.col("isAdult") == 0)
        .filter(F.col("genres").isNotNull())
        .join(popular_ratings, on="tconst", how="inner")
        .select("tconst", "titleType", "startYear", "genres", "averageRating", "numVotes")
    )

    akas_original = (
        akas_df
        .filter(F.col("isOriginalTitle") == 1)
        .filter(F.col("title").isNotNull())
        .select("titleId", "title")
    )

    titles_with_genres = (
        akas_original
        .join(F.broadcast(titles_rated), akas_original["titleId"] == titles_rated["tconst"], how="inner")
        .dropDuplicates(["tconst"])
        .withColumn("genre", F.explode(F.split(F.col("genres"), ",")))
        .filter((F.col("genre").isNotNull()) & (F.col("genre") != ""))
        .select("genre", "title", "titleType", "startYear", "averageRating", "numVotes")
    )

    window_spec_genre = (
        Window.partitionBy("genre")
        .orderBy(F.col("averageRating").desc(), F.col("numVotes").desc())
    )

    result_t8 = (
        titles_with_genres
        .withColumn("rank_in_genre", F.row_number().over(window_spec_genre))
        .filter(F.col("rank_in_genre") <= 10)
        .select("genre", "title", "titleType", "startYear", "averageRating", "numVotes", "rank_in_genre")
        .orderBy(F.col("genre").asc(), F.col("rank_in_genre").asc())
        .cache()
    )

    result_t8.show(5, truncate=False)
    total_rows = result_t8.count()
    print(f"Усього знайдено записів (Завдання 8): {total_rows}", flush=True)
    write_data(result_t8, "task8_top10_by_genre")
    result_t8.unpersist()
    return result_t8


if __name__ == "__main__":
    spark_session = create_spark_session("IMDb_Lab4_Tasks_7_8", driver_memory="5g")
    try:
        run_task_7(spark_session)
        run_task_8(spark_session)
    finally:
        spark_session.stop()
