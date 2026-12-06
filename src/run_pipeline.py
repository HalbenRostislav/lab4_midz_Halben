"""
Єдина точка запуску всього ETL-конвеєра лабораторної роботи №4 (завдання 1–8)
та побудови візуалізацій результатів.
"""

from etl_core import create_spark_session, run_smoke_test
from tasks_1_3 import run_task_1, run_task_2, run_task_3
from tasks_4_6 import run_task_4, run_task_5, run_task_6
from tasks_7_8 import run_task_7, run_task_8
from visualize import main as build_visualizations


def main() -> None:
    spark = create_spark_session("IMDb_Lab4_Full_Pipeline", driver_memory="5g")
    try:
        print(f"Ініціалізовано Spark версії: {spark.version}", flush=True)
        run_smoke_test(spark)
        run_task_1(spark)
        run_task_2(spark)
        run_task_3(spark)
        run_task_5(spark)
        run_task_6(spark)
        run_task_4(spark)
        run_task_7(spark)
        run_task_8(spark)
    finally:
        spark.stop()

    build_visualizations()


if __name__ == "__main__":
    main()
