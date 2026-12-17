# Databricks notebook source
# Databricks notebook source
# MAGIC %md
# MAGIC # Spori kod
# MAGIC
# MAGIC Kolega je napisao odgovore na pet poslovnih pitanja. Rezultati su tačni, ali je kod spor.
# MAGIC Pokrenite ga kad job obradi svih šest dana i zapišite šta ispiše.

# COMMAND ----------

from pyspark.sql import functions as F

PRODAJA = "workspace.projekat_refined.prodaja"
PROIZVODI = "workspace.projekat_raw.proizvodi"

# COMMAND ----------

# MAGIC %md
# MAGIC ## A. Koliki je prihod svake prodavnice?

# COMMAND ----------

prodavnice = spark.table(PRODAJA).select("prodavnica").distinct().collect()

rezultat = []
for p in prodavnice:
    prihod = (
        spark.table(PRODAJA)
        .filter(F.col("prodavnica") == p.prodavnica)
        .agg(F.sum("iznos"))
        .collect()[0][0]
    )
    rezultat.append((p.prodavnica, prihod))

for red in sorted(rezultat, key=lambda r: r[1], reverse=True):
    print(red)

# COMMAND ----------

# MAGIC %md
# MAGIC ## B. Koliko računa je veće od 10.000 dinara?

# COMMAND ----------

stavke = spark.table(PRODAJA).select("racun_id", "iznos").collect()

racuni = {}
for s in stavke:
    racuni[s.racun_id] = racuni.get(s.racun_id, 0) + s.iznos

veliki = [racun_id for racun_id, iznos in racuni.items() if iznos > 10000]
print("Računa preko 10.000:", len(veliki))

# COMMAND ----------

# MAGIC %md
# MAGIC ## C. Koliki je prihod svake kategorije i koliki je njen udeo u ukupnom prihodu?

# COMMAND ----------

proizvodi = spark.table(PROIZVODI).select(
    F.col("product_id").cast("int").alias("product_id"),
    F.col("category").alias("kategorija"),
)
df = (
    spark.table(PRODAJA)
    .join(proizvodi, "product_id", "left")
    .withColumn("kategorija", F.coalesce("kategorija", F.lit("nepoznato")))
)

print("Redova:", df.count())

ukupno = df.agg(F.sum("iznos")).collect()[0][0]

po_kategoriji = (
    df.groupBy("kategorija")
    .agg(F.sum("iznos").alias("prihod"))
    .withColumn("udeo", F.round(F.col("prihod") / ukupno * 100, 2))
    .orderBy(F.col("prihod").desc())
)
display(po_kategoriji)

# COMMAND ----------

# MAGIC %md
# MAGIC ## D. Koji proizvod je svakog dana prodat u najviše komada?

# COMMAND ----------

dani = spark.table(PRODAJA).select("datum").distinct().orderBy("datum").collect()

for d in dani:
    najbolji = (
        spark.table(PRODAJA)
        .filter(F.col("datum") == d.datum)
        .groupBy("product_id")
        .agg(F.sum("kolicina").alias("komada"))
        .orderBy(F.col("komada").desc(), "product_id")
        .first()
    )
    proizvod = (
        spark.table(PROIZVODI)
        .filter(F.col("product_id").cast("int") == najbolji.product_id)
        .select("name")
        .first()
    )
    naziv = proizvod.name if proizvod else "nepoznat"
    print(d.datum, naziv, najbolji.komada)

# COMMAND ----------

# MAGIC %md
# MAGIC ## E. Koliki je prosečan račun kupaca sa karticom, a koliki bez kartice? Gde je prosečan račun najveći?

# COMMAND ----------

@F.udf("string")
def tip_kupca(customer_id):
    if customer_id is None:
        return "bez kartice"
    return "sa karticom"


racuni = (
    spark.table(PRODAJA)
    .withColumn("tip", tip_kupca("customer_id"))
    .groupBy("racun_id", "prodavnica", "tip")
    .agg(F.sum("iznos").alias("ukupno"))
)

print("Računa:", racuni.count())

for tip in ["sa karticom", "bez kartice"]:
    deo = racuni.filter(F.col("tip") == tip)
    broj = deo.count()
    prosek = deo.agg(F.avg("ukupno")).first()[0]
    print(tip, "- računa:", broj, "prosečan račun:", round(prosek, 2))

najveci = (
    racuni.groupBy("prodavnica", "tip")
    .agg(F.avg("ukupno").alias("prosek"))
    .orderBy(F.col("prosek").desc())
    .first()
)
print("Najveći prosečan račun:", najveci.prodavnica, najveci.tip, round(najveci.prosek, 2))


# COMMAND ----------

from pyspark.sql import functions as F

prodaja = spark.table('workspace.projekat_refined.prodaja')
proizvodi = spark.table('workspace.projekat_raw.proizvodi')

# COMMAND ----------

# Moj kod :
# A. Koliki je prihod svake prodavnice?

prihod_po_radnji = prodaja.groupBy('prodavnica').agg(F.round(F.sum('iznos'),2).alias('prihod'))

prihod_po_radnji.show()


# COMMAND ----------

# B. Koliko računa je veće od 10.000 dinara?

racun = prodaja.groupBy('order_id').agg(F.round(F.sum('iznos'),2).alias('iznos_racuna')).filter(F.col('iznos_racuna') > 10000)

racun.show()



# COMMAND ----------

# C. Koliki je prihod svake kategorije i koliki je njen udeo u ukupnom prihodu?

prihod_kategorije = prodaja.join(proizvodi, 'product_id', 'inner').groupBy('category').agg(F.sum('iznos').alias('prihod_po_kategoriji'))

prihod_kategorije.show()