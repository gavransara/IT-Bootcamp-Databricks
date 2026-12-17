# Databricks notebook source
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists workspace.projekat_refined;

# COMMAND ----------

proizvodi = spark.sql("""
            select distinct product_id, name as naziv, category as kategorija, price::double as cena
            from workspace.projekat_raw.proizvodi                            
""")

# COMMAND ----------

proizvodi.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_refined.proizvodi')