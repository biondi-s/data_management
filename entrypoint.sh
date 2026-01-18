#!/bin/sh

FROM=$1
TO=$2
TOPIC=$3
SENTIMENT=$4

zip -r modules.zip gimbo

spark-submit --master local[*] \
  --packages com.johnsnowlabs.nlp:spark-nlp_2.12:3.0.1,org.apache.hadoop:hadoop-aws:3.1.2,mysql:mysql-connector-java:8.0.23,org.mongodb.spark:mongo-spark-connector_2.12:3.0.1 \
  --conf spark.hadoop.fs.s3a.endpoint=localhost:9000 \
  --conf spark.hadoop.fs.s3a.access.key=minio \
  --conf spark.hadoop.fs.s3a.secret.key=minio123 \
  --conf spark.hadoop.fs.s3a.connection.ssl.enabled=false \
  --conf spark.hadoop.fs.s3a.path.style.access=true \
  --conf spark.hadoop.fs.s3n.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
  --conf spark.hadoop.fs.s3a.committer.name=directory \
  --conf spark.hadoop.fs.s3a.committer.staging.conflict-mode=replace \
  --conf spark.hadoop.fs.s3a.committer.staging.tmp.path=/tmp/staging \
  --conf spark.mongodb.input.partitionerOptions.partitionKey=date \
  --conf spark.mongodb.input.partitionerOptions.partitionSizeMB=200 \
  --conf spark.driver.cores=12 \
  --conf spark.driver.memory=30g \
  --py-files modules.zip \
  scripts/submit_integration.py --from $FROM --to $TO --topic $TOPIC $SENTIMENT