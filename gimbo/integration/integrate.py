import datetime
from typing import List

import pyspark.sql.functions as F
import yaml
from pyspark.sql import DataFrame, Window
from pyspark.sql.functions import col, udf, datediff, lead, explode
from pyspark.sql.types import DateType, ArrayType

from .sentiment import SentimentPipeline
from .spark_session import SparkDataAccessor


class Integrator(object):

    def __init__(self, app_conf: yaml, make_sentiment: bool = False):
        self.app_conf = app_conf  # static configuration like spark resources, database properties, etc.
        self._spark_accessor = SparkDataAccessor("dmv")
        self._make_sentiment = make_sentiment
        if make_sentiment:
            self._sentiment_pipeline = SentimentPipeline(app_conf['sentiment']['preprocess'])

    def integrate(self, start_date: datetime.datetime, end_date: datetime.datetime, topic: str):

        stocks = self._spark_accessor.read_stocks(self.app_conf['stocks'], start_date, end_date, topic)

        missing_stocks = self._get_fill_dates_df(stocks, "Date", [])
        stocks = stocks.union(missing_stocks).cache()

        tweets = self._spark_accessor.read_tweets(self.app_conf['tweets']['uri'], start_date, end_date, topic)

        tweets = tweets \
            .withColumn('_date', F.expr('to_date(date)')) \
            .cache()

        if self._make_sentiment:
            tweets = self._sentiment_pipeline.analyze(tweets)

        #     .withColumn('coordinates', F.UserDefinedFunction(retrieve_coordinates(F.col('user')),   T.StructType([
        #            T.StructField("longitude", T.FloatType(), False),
        #           T.StructField("latitude", T.FloatType(), False)])))

        joined = tweets.join(stocks, tweets._date == stocks.Date, how='left')

        joined = joined.select(['_date', 'content', 'sentiment', 'statistics', 'user', 'location', 'lang',
                                'stock', 'volume', 'open', 'close', 'high', 'low'])

        joined \
            .coalesce(12) \
            .write \
            .mode('overwrite') \
            .save(
            f"{self.app_conf['output']['uri']}{topic}_{start_date.strftime('%Y-%d-%m')}_{end_date.strftime('%Y-%d-%m')}")


    @staticmethod
    def _get_next_dates(start_date: datetime.date, diff: int) -> List:
        return [start_date + datetime.timedelta(days=days) for days in range(1, diff)]

    @staticmethod
    def _get_fill_dates_df(df: DataFrame, date_column: str,
                           group_columns: List[str]) -> DataFrame:
        get_next_dates_udf = udf(Integrator._get_next_dates, ArrayType(DateType()))

        window = Window.orderBy(*group_columns, date_column)

        return df.withColumn("_diff", datediff(lead(date_column, 1).over(window), date_column)) \
            .filter(col("_diff") > 1).withColumn("_next_dates", get_next_dates_udf(date_column, "_diff")) \
            .withColumn(date_column, explode("_next_dates")) \
            .drop("_diff", "_next_dates")
