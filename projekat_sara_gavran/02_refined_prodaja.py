# Databricks notebook source
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists workspace.projekat_refined;

# COMMAND ----------

prodaja = spark.sql("""
        select distinct order_id, created_at::date as datum, created_at::timestamp as vreme, customer_id, store as prodavnica, product_id, qty::int as kolicina, unit_price::double as cena, round(qty::int * unit_price::double, 2) as iznos
        from workspace.projekat_raw.prodaja                           
""")

# COMMAND ----------

#U prodaji se pojavljuje proizvod koji nikad ne stigne na spisak proizvoda.


# COMMAND ----------

prodaja.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_refined.prodaja')