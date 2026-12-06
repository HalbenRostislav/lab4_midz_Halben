"""
Базовий модуль ETL-конвеєра для лабораторної роботи №4.
Містить налаштування SparkSession, схеми даних IMDb та функції читання/запису TSV.
"""

import csv
import os
import shutil
import sys
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
import pyspark.sql.functions as F
import pyspark.sql.types as T


# Шляхи до каталогів проєкту (визначаються відносно кореня репозиторію)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "imdb-data"
RESULTS_DIR = BASE_DIR / "imdb-results"


# Явні StructType-схеми для 7 таблиць бази даних IMDb
SCHEMA_NAME_BASICS = T.StructType([
    T.StructField("nconst", T.StringType(), False),
    T.StructField("primaryName", T.StringType(), True),
    T.StructField("birthYear", T.IntegerType(), True),
    T.StructField("deathYear", T.IntegerType(), True),
    T.StructField("primaryProfession", T.StringType(), True),
    T.StructField("knownForTitles", T.StringType(), True),
])

SCHEMA_TITLE_AKAS = T.StructType([
    T.StructField("titleId", T.StringType(), False),
    T.StructField("ordering", T.IntegerType(), False),
    T.StructField("title", T.StringType(), True),
    T.StructField("region", T.StringType(), True),
    T.StructField("language", T.StringType(), True),
    T.StructField("types", T.StringType(), True),
    T.StructField("attributes", T.StringType(), True),
    T.StructField("isOriginalTitle", T.IntegerType(), True),
])

SCHEMA_TITLE_BASICS = T.StructType([
    T.StructField("tconst", T.StringType(), False),
    T.StructField("titleType", T.StringType(), True),
    T.StructField("primaryTitle", T.StringType(), True),
    T.StructField("originalTitle", T.StringType(), True),
    T.StructField("isAdult", T.IntegerType(), True),
    T.StructField("startYear", T.IntegerType(), True),
    T.StructField("endYear", T.IntegerType(), True),
    T.StructField("runtimeMinutes", T.IntegerType(), True),
    T.StructField("genres", T.StringType(), True),
])

SCHEMA_TITLE_CREW = T.StructType([
    T.StructField("tconst", T.StringType(), False),
    T.StructField("directors", T.StringType(), True),
    T.StructField("writers", T.StringType(), True),
])

SCHEMA_TITLE_EPISODE = T.StructType([
    T.StructField("tconst", T.StringType(), False),
    T.StructField("parentTconst", T.StringType(), True),
    T.StructField("seasonNumber", T.IntegerType(), True),
    T.StructField("episodeNumber", T.IntegerType(), True),
])

SCHEMA_TITLE_PRINCIPALS = T.StructType([
    T.StructField("tconst", T.StringType(), False),
    T.StructField("ordering", T.IntegerType(), False),
    T.StructField("nconst", T.StringType(), True),
    T.StructField("category", T.StringType(), True),
    T.StructField("job", T.StringType(), True),
    T.StructField("characters", T.StringType(), True),
])

SCHEMA_TITLE_RATINGS = T.StructType([
    T.StructField("tconst", T.StringType(), False),
    T.StructField("averageRating", T.DoubleType(), True),
    T.StructField("numVotes", T.IntegerType(), True),
])


def create_spark_session(
    app_name: str = "IMDb_ETL_Lab4",
    driver_memory: str = "5g",
) -> SparkSession:
    """
    Ініціалізує та повертає локальну сесію SparkSession із заданим лімітом пам'яті.
    """
    # Явно задаємо інтерпретатор поточного .venv для драйвера та воркерів Spark
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.driver.memory", driver_memory)
        .config("spark.sql.shuffle.partitions", "32")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_data(
    spark_session: SparkSession,
    file_name: str,
    schema: T.StructType,
) -> DataFrame:
    """
    Універсальна функція для читання TSV-файлів IMDb (.tsv або .tsv.gz).
    Обробляє заголовки, роздільник табуляції та замінює '\\N' на None.
    """
    file_path = str(DATA_DIR / file_name)
    df = spark_session.read.csv(
        file_path,
        header=True,
        sep="\t",
        nullValue="\\N",
        quote="",
        schema=schema,
    )

    # Додаткова заміна можливих рядкових маркерів '\N' на None
    for field in df.schema.fields:
        if isinstance(field.dataType, T.StringType):
            df = df.withColumn(
                field.name,
                F.when(F.col(field.name) == "\\N", None).otherwise(F.col(field.name)),
            )
    return df


def write_data(df: DataFrame, task_name: str, preview_rows: int = 0) -> Path:
    """
    Записує результат DataFrame у форматі TSV до каталогу imdb-results/<task_name>.
    Якщо на Windows відсутній winutils.exe (HADOOP_HOME), автоматично
    використовує потоковий запис через df.toLocalIterator() без Python worker-ів.
    За потреби виводить preview_rows перших рядків із записаного результату,
    щоб уникнути повторного обчислення важких трансформацій.
    """
    output_dir = RESULTS_DIR / task_name
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    print(f"Запис результату у: {output_dir}", flush=True)
    try:
        df.write.csv(
            str(output_dir),
            header=True,
            sep="\t",
            mode="overwrite",
        )
        if preview_rows > 0:
            df.show(preview_rows, truncate=False)
    except Exception as exc:
        err_text = str(exc)
        if "HADOOP_HOME" not in err_text and "winutils" not in err_text:
            raise

        print("Попередження: HADOOP_HOME/winutils.exe не знайдено, виконується потоковий запис TSV.", flush=True)
        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        columns = df.columns
        out_file = output_dir / "part-00000.tsv"
        written = 0
        sample_rows = []
        with open(out_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(
                f,
                delimiter="\t",
                lineterminator="\n",
                quoting=csv.QUOTE_MINIMAL,
            )
            writer.writerow(columns)
            for row in df.toLocalIterator():
                if preview_rows > 0 and len(sample_rows) < preview_rows:
                    sample_rows.append(row)
                writer.writerow(["" if v is None else v for v in row])
                written += 1

        (output_dir / "_SUCCESS").touch()
        print(f"Успішно записано рядків: {written} -> {out_file.name}", flush=True)
        if preview_rows > 0 and sample_rows:
            preview_df = df.sparkSession.createDataFrame(sample_rows, schema=df.schema)
            preview_df.show(preview_rows, truncate=False)

    return output_dir


def run_smoke_test(spark_session: SparkSession) -> None:
    """
    Перевіряє працездатність SparkSession на тестовому DataFrame з 3 рядків.
    """
    test_schema = T.StructType([
        T.StructField("id", T.IntegerType(), False),
        T.StructField("title", T.StringType(), True),
        T.StructField("year", T.IntegerType(), True),
    ])
    sample_rows = [
        (1, "Тіні забутих предків", 1965),
        (2, "Земля", 1930),
        (3, "Памфір", 2022),
    ]
    test_df = spark_session.createDataFrame(sample_rows, schema=test_schema)
    print("Тестовий DataFrame (перевірка Spark):")
    test_df.show(truncate=False)
    write_data(test_df, "test_df")


if __name__ == "__main__":
    spark = create_spark_session()
    try:
        print(f"Версія Spark: {spark.version}")
        run_smoke_test(spark)
    finally:
        spark.stop()
