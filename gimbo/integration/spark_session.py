import datetime

import yaml

try:
    from pyspark import SparkContext
    from pyspark import SparkConf
    from pyspark.sql import SparkSession, HiveContext, DataFrame
    from pyspark.sql.functions import pandas_udf, PandasUDFType
    import pyspark.sql.functions as F
    import pyspark.sql.types as T
except ImportError as e:
    print ("Error importing Spark Modules", e)


class SparkDataAccessor(object):

    def __init__(self, app_name):
        self._spark = self.get_spark(app_name)

    @staticmethod
    def get_spark(app_name: str) -> SparkSession:
        return SparkSession \
            .builder \
            .appName(app_name) \
            .getOrCreate()

    def read_stocks(self, conf: yaml, start: datetime.datetime, end: datetime.datetime, topic: str) -> DataFrame:

        stocks = self._spark.read.format("jdbc").options(
            url=conf.get('uri'),
            driver="com.mysql.jdbc.Driver",
            dbtable="stocks",
            user=conf.get('user'),
            password=conf.get('pass')).load()

        stocks = stocks \
            .where(stocks.Date >= start) \
            .where(stocks.Date <= end) \
            .where(stocks.stock == topic) \
            .drop(stocks.Currency)

        return stocks

    def read_tweets(self, tweets_url: str, start: datetime.datetime, end: datetime.datetime, topic: str) -> DataFrame:

        tweets = self._spark.read.format("mongo").option(
            "uri", f"{tweets_url}_{topic}") \
            .load()

        tweets = tweets \
            .where(tweets.date >= start) \
            .where(tweets.date <= end)

        return tweets
