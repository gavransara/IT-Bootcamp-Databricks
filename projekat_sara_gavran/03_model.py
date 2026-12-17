# Databricks notebook source
from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists workspace.projekat_modeled

# COMMAND ----------

prodaja = spark.table('workspace.projekat_refined.prodaja')
kupci = spark.table('workspace.projekat_refined.kupci')
proizvodi = spark.table('workspace.projekat_refined.proizvodi')

# COMMAND ----------

proizvodi = spark.sql("""
            select *
            from workspace.projekat_refined.prodaja                         
""")

proizvodi.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_modeled.proizvodi')

# COMMAND ----------

kupci = spark.sql("""
            select *
            from workspace.projekat_refined.kupci                         
""")

proizvodi.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_modeled.kupci')

# COMMAND ----------

prodaja = spark.sql("""
            select *
            from workspace.projekat_refined.prodaja                        
""")

proizvodi.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_modeled.prodaja')

# COMMAND ----------

#koliko se prodalo, čega, kome, u kojoj prodavnici i kog dana.
podaci_o_prodaji = prodaja.join(kupci, 'customer_id', 'left').join(proizvodi, 'product_id', 'inner').groupBy('ime', 'prodavnica', 'kategorija', 'datum').agg(F.round(F.sum('iznos'),2).alias('iznos_prodaje'), F.round(F.sum('kolicina'),2).alias('prodata_kolicina'))


# COMMAND ----------

podaci_o_prodaji.write.format('delta').mode('overwrite').saveAsTable('workspace.projekat_modeled.podaci_o_prodaji')