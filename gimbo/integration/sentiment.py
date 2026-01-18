import pyspark.sql.functions as F
from pyspark.sql import DataFrame
from sparknlp.pretrained import PretrainedPipeline


class SentimentPipeline(object):

    def __init__(self, make_preprocess: bool = False):
        self._pipeline = PretrainedPipeline("analyze_sentimentdl_use_twitter", lang="en")
        self.make_preprocess = make_preprocess

    def analyze(self, documents: DataFrame) -> DataFrame:
        if self.make_preprocess:
            documents = self.preprocess(documents)

        # pretrained twitter model wants the target column to be named """text"""
        # analyze only english documents
        english_documents = documents.where(documents.lang == 'en').select(['id', 'content'])
        english_documents = self._pipeline.transform(english_documents.withColumnRenamed("content", "text"))

        english_documents = english_documents \
            .withColumn("sentiments", F.expr("explode(sentiment) sentiments")) \
            .withColumn("sentiment", F.expr("sentiments.result")) \
            .drop("text", "sentiments", "sentence_embeddings", "document") \

        _all = documents.join(english_documents, documents.id == english_documents.id, how='left')

        return _all

    @staticmethod
    def preprocess(documents: DataFrame) -> DataFrame:
        return documents
