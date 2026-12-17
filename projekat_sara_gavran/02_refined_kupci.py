# Databricks notebook source
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists workspace.projekat_refined;

# COMMAND ----------

kupci = spark.sql("""
            select distinct customer_id, name as ime, email, phone as telefon, city as grad
            from workspace.projekat_raw.kupci
                  """)

# COMMAND ----------

def parsiranje(phone):
    if phone is None:
        return None
    elif phone[0:4] == '+381':
        return phone.strip().replace('/', '').replace('-', '').replace(' ', '')
    elif phone[0] == '0':
        return '381' + phone.strip().replace('/', '').replace('-', '').replace(' ', '')[1:]

parsiranje_udf = F.udf(parsiranje, 'string')

kupci = kupci.withColumn('telefon',parsiranje_udf(F.col('telefon')))


# COMMAND ----------

kupci.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_refined.kupci')