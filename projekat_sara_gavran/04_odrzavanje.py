# Databricks notebook source
spark.sql("""
    OPTIMIZE workspace.projekat_refined.prodaja
""").show(truncate=False)

spark.sql("""
    OPTIMIZE workspace.projekat_refined.kupci
""").show(truncate=False)

spark.sql("""
    OPTIMIZE workspace.projekat_refined.proizvodi
""").show(truncate=False) 

spark.sql("""
    OPTIMIZE workspace.projekat_modeled.podaci_o_prodaji
""").show(truncate=False) 