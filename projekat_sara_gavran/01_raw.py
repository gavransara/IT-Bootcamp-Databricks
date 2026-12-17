# Databricks notebook source
# MAGIC %sql
# MAGIC create schema if not exists workspace.projekat_raw;
# MAGIC
# MAGIC create volume if not exists workspace.projekat_raw.fajlovi;
# MAGIC

# COMMAND ----------

spark.sql("""
  create or replace table workspace.projekat_raw.prodaja as
    select *, _metadata.file_name AS izvorni_fajl
    from read_files('/Volumes/workspace/projekat_raw/fajlovi/prodaja/', format => 'csv',header => true, inferColumnTypes => false)
 """)

spark.sql("""
  create or replace table workspace.projekat_raw.kupci as
    select *, _metadata.file_name AS izvorni_fajl
    from read_files('/Volumes/workspace/projekat_raw/fajlovi/kupci/', format => 'csv',header => true, inferColumnTypes => false)
 """)

spark.sql("""
  create or replace table workspace.projekat_raw.proizvodi as
    select *, _metadata.file_name AS izvorni_fajl
    from read_files('/Volumes/workspace/projekat_raw/fajlovi/proizvodi/', format => 'csv',header => true, inferColumnTypes => false)
 """)


# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC select count(*)
# MAGIC from workspace.projekat_raw.prodaja
# MAGIC where izvorni_fajl like '%2024-03-01%'