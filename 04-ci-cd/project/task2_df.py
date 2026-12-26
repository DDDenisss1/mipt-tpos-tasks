#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, regexp_replace, lower, split, posexplode,
    concat_ws, count, log, lead, lit, trim, monotonically_increasing_id
)
from pyspark.sql.window import Window
from pyspark.sql.types import StructType, StructField, LongType, StringType


def calculate_collocations(spark, articles_path, stop_words_path, min_count=500):
    if min_count < 1:
        raise ValueError("min_count must be positive")

    # Загружаем список стоп-слов и статьи Wikipedia
    stop_words_df = spark.read.text(stop_words_path) \
        .select(lower(trim(col("value"))).alias("stop"))

    schema = StructType([
        StructField("id", LongType(), True),
        StructField("text", StringType(), True)
    ])

    articles_df = spark.read.csv(
        articles_path,
        sep="\t",
        header=False,
        schema=schema
    )

    # Строки с некорректным ID отбрасываем; отдельный ключ строки не
    # позволяет соединять слова даже при повторении ID статей.
    processed_df = articles_df.filter(col("id").isNotNull()).withColumn(
        "article_row", monotonically_increasing_id()
    ).withColumn(
        "words",
        split(lower(col("text")), r"\s+")
    )

    exploded_df = processed_df.select(
        col("article_row"),
        posexplode(col("words")).alias("pos", "word")
    )

    exploded_df = exploded_df.withColumn(
        "word",
        regexp_replace(col("word"), r"^\W+|\W+$", "")
    )

    # Оставляем английские слова, исключая пустые строки и стоп-слова
    valid_words_df = exploded_df \
        .filter(col("word") != "") \
        .filter(col("word").rlike("^[a-z]+$")) \
        .join(stop_words_df, col("word") == col("stop"), "left_anti")

    # Кэшируем данные, так как они используются в нескольких вычислениях
    valid_words_df.cache()

    total_words_count = valid_words_df.count()

    # Подсчитываем частоту каждого слова
    word_counts_df = valid_words_df.groupBy("word") \
        .agg(count("*").alias("word_count"))

    word_counts_df.cache()

    # Формируем биграммы из соседних слов после фильтрации
    # Разбиение по ключу строки исключает объединение слов из разных статей
    window_spec = Window.partitionBy("article_row").orderBy("pos")

    bigrams_df = valid_words_df \
        .withColumn("next_word", lead("word").over(window_spec)) \
        .filter(col("next_word").isNotNull()) \
        .select(
            concat_ws("_", col("word"), col("next_word")).alias("bigram"),
            col("word").alias("w1"),
            col("next_word").alias("w2")
        )

    bigrams_df.cache()

    total_pairs_count = bigrams_df.count()

    try:
        # Если биграмм нет, возвращаем пустой результат
        if total_pairs_count == 0:
            return []

        bigram_counts_df = bigrams_df.groupBy("bigram") \
            .agg(count("*").alias("count"))

        # Исключаем биграммы с частотой ниже заданного порога
        filtered_bigrams_df = bigram_counts_df \
            .filter(col("count") >= min_count)

        final_df = filtered_bigrams_df \
            .withColumn("w1", split(col("bigram"), "_").getItem(0)) \
            .withColumn("w2", split(col("bigram"), "_").getItem(1))

        # Присоединяем частоты первого и второго слова каждой биграммы
        df_j1 = final_df.join(
            word_counts_df.withColumnRenamed("word", "w1_join"),
            final_df.w1 == col("w1_join"),
            "left"
        ).withColumnRenamed("word_count", "count_w1") \
         .drop("w1_join")

        df_j2 = df_j1.join(
            word_counts_df.withColumnRenamed("word", "w2_join"),
            df_j1.w2 == col("w2_join"),
            "left"
        ).withColumnRenamed("word_count", "count_w2") \
         .drop("w2_join")

        # Рассчитываем вероятности появления слов и биграмм,
        # затем PMI и нормализованный PMI (NPMI)
        # Исключаем P_ab = 1, чтобы избежать деления на ноль.
        df_npmi = df_j2 \
            .withColumn("P_ab", col("count") / lit(total_pairs_count)) \
            .withColumn("P_a", col("count_w1") / lit(total_words_count)) \
            .withColumn("P_b", col("count_w2") / lit(total_words_count)) \
            .filter(col("P_ab") < 1) \
            .withColumn("PMI", log(col("P_ab") / (col("P_a") * col("P_b")))) \
            .withColumn("NPMI", -col("PMI") / log(col("P_ab")))

        result = df_npmi \
            .orderBy(col("NPMI").desc(), col("bigram")) \
            .select("bigram") \
            .limit(39)

        return [row.bigram for row in result.collect()]

    finally:
        # Освобождаем кэшированные данные после вычислений
        valid_words_df.unpersist()
        word_counts_df.unpersist()
        bigrams_df.unpersist()


def main():
    # Получаем пути к входным данным и порог частоты из аргументов запуска
    parser = argparse.ArgumentParser()

    parser.add_argument("--articles", required=True)
    parser.add_argument("--stop-words", required=True)
    parser.add_argument("--min-count", type=int, default=500)

    args = parser.parse_args()
    if args.min_count < 1:
        parser.error("--min-count must be positive")

    # Ограничиваем ресурсы Spark для запуска в контейнерах и виртуальных машинах
    spark = SparkSession.builder \
        .master("local[2]") \
        .appName("WikiCollocations") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    try:
        result = calculate_collocations(
            spark,
            args.articles,
            args.stop_words,
            args.min_count
        )

        for bigram in result:
            print(bigram)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
