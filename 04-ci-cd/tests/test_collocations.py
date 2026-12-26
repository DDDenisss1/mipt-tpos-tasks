import pytest
from pyspark.sql import SparkSession
from project.task2_df import calculate_collocations


@pytest.fixture(scope="session")
def spark():
    session = SparkSession.builder \
        .master("local[2]") \
        .appName("CollocationsTests") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()

    session.sparkContext.setLogLevel("ERROR")

    yield session

    session.stop()


# Проверяем формирование биграмм и сортировку по NPMI
# Для тестирования используем временные файлы вместо основного датасета
def test_collocations(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"

    articles.write_text(
        "1\tNew York\n"
        "2\tNew York\n"
        "3\tLos Angeles\n",
        encoding="utf-8"
    )

    stop_words.write_text("the\n", encoding="utf-8")

    result = calculate_collocations(
        spark, str(articles), str(stop_words), min_count=1
    )

    assert result == ["new_york", "los_angeles"]


# Проверяем фильтрацию биграмм по минимальной частоте
# В результате должна остаться только биграмма,
# которая встречается не менее двух раз.
def test_min_count(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"

    articles.write_text(
        "1\tNew York\n"
        "2\tNew York\n"
        "3\tLos Angeles\n",
        encoding="utf-8"
    )

    stop_words.write_text("the\n", encoding="utf-8")

    result = calculate_collocations(
        spark, str(articles), str(stop_words), min_count=2
    )

    assert result == ["new_york"]


def test_stop_words(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"

    articles.write_text(
        "1\tNew and York\n"
        "2\tLos and Angeles\n",
        encoding="utf-8"
    )

    stop_words.write_text("and\n", encoding="utf-8")

    result = calculate_collocations(
        spark, str(articles), str(stop_words), min_count=1
    )

    assert result == ["los_angeles", "new_york"]


# Проверяем граничный случай: из одного слова
# невозможно сформировать биграмму.
def test_no_bigrams(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"

    articles.write_text("1\tHello\n", encoding="utf-8")
    stop_words.write_text("the\n", encoding="utf-8")

    result = calculate_collocations(
        spark, str(articles), str(stop_words), min_count=1
    )

    assert result == []

def test_article_boundaries_and_normalization(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"
    articles.write_text(
        "1\tNew  AND York\n1\tLos Angeles\n"
        "bad\tIgnore This\n2\tSolo\n",
        encoding="utf-8",
    )
    stop_words.write_text(" AND \n", encoding="utf-8")
    assert calculate_collocations(
        spark, str(articles), str(stop_words), min_count=1
    ) == ["los_angeles", "new_york"]


def test_invalid_threshold(spark):
    with pytest.raises(ValueError, match="positive"):
        calculate_collocations(spark, "unused", "unused", min_count=0)


def test_single_distinct_bigram(spark, tmp_path):
    articles = tmp_path / "articles.tsv"
    stop_words = tmp_path / "stop_words.txt"
    articles.write_text("1\tNew York\n2\tNew York\n", encoding="utf-8")
    stop_words.write_text("the\n", encoding="utf-8")
    assert calculate_collocations(
        spark, str(articles), str(stop_words), min_count=1
    ) == []
