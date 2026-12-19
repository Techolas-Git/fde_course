"""Self-study · the same daily summary in PySpark (run in Google Colab: !pip install pyspark).
NOT run where the course materials were built (no PySpark there). Compare your output with
the daily_summary table from the Kayal ETL: the numbers must match."""
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("kayal").getOrCreate()
lines = spark.read.csv("sales_lines.csv", header=True, inferSchema=True)   # export it: \copy sales_lines TO 'sales_lines.csv' CSV HEADER
summary = (lines.groupBy("sale_date", "branch_id")
                .agg(F.countDistinct("bill_no").alias("bills"), F.count("*").alias("lines"), F.sum("amount").alias("revenue"))
                .orderBy("sale_date", "branch_id"))
summary.show()
