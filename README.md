# Tweet-Driven Market Signals

Final project for the Data Management and Visualization course (Data Science Master).
The project investigates whether public sentiment and activity on Twitter correlate with
and possibly anticipate movements in stock and cryptocurrency markets.

## Project goals
- Collect historical tweets for a given topic (stock ticker or crypto symbol).
- Collect historical market prices for the same asset and time window.
- Integrate the two datasets at daily granularity.
- Enrich tweets with sentiment analysis.
- Explore correlation and potential causality between tweet dynamics and price movements.

## Research questions
- Does tweet volume and sentiment correlate with price changes?
- Are there lead-lag relationships that suggest tweets precede market moves?
- Do results differ between traditional stocks and crypto assets?

## System overview
The pipeline is divided into ingestion, storage, integration, and analysis stages.

1. **Tweet ingestion** (MongoDB)
   - Uses `snscrape` to collect tweets for a query, user, and time window.
   - Stored in MongoDB with a topic-specific collection.
2. **Market data ingestion** (MySQL)
   - Uses `investpy` to retrieve historical stock or crypto prices.
   - Stored in MySQL in the `stocks` table.
3. **Integration & sentiment** (Spark + Spark NLP)
   - Reads tweets from MongoDB and prices from MySQL.
   - Optionally computes sentiment using a pretrained Twitter model.
   - Joins on daily date and writes output to MinIO via S3A.
4. **Analysis & visualization**
   - Notebooks explore correlation/causality and create visual summaries.

## Data sources
- **Twitter**: `snscrape` (no API keys required).
- **Stocks/Crypto**: `investpy` (public historical data).
- **Sentiment**: Spark NLP pretrained model `analyze_sentimentdl_use_twitter`.

## Storage and infrastructure
- **MongoDB**: raw tweets (`dmv.tweets_<topic>`).
- **MySQL**: historical prices (`dmv.stocks`).
- **MinIO**: integrated dataset (`s3a://dmv/<topic>_start_end`).
- **Nginx**: load-balanced entrypoint for MinIO (S3A endpoint).

## Repository structure
- `scripts/`: command-line entry points for ingestion and integration.
- `gimbo/`: core Python modules (tweets, stocks, integration, storage).
- `conf/`: application and logging configuration.
- `notebooks/`: preprocessing and analysis notebooks.
- `docker-compose.yml`: local stack for MySQL, MongoDB, MinIO.
- `entrypoint.sh`: Spark integration runner with required packages.

## Requirements
- Python 3.8+ (tested with `pyspark==3.1.1`).
- Java 8+ for Spark.
- Docker + Docker Compose for databases and MinIO.

Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Local services (Docker)
Start MySQL, MongoDB, MinIO, and Admin UIs:
```bash
docker-compose up -d
```

Service endpoints:
- MySQL: `localhost:3306` (db `dmv`, user `user`, pass `pass`)
- MongoDB: `localhost:27017` (db `dmv`, root `example`)
- Adminer (MySQL UI): `http://localhost:8080`
- Mongo Express: `http://localhost:8081`
- MinIO (S3): `http://localhost:9000` (user `minio`, pass `minio123`)

Note: `docker-compose.yml` mounts volumes under `/opt/...`. If you are on macOS,
you may want to change those to a local path you own.

## Configuration
Main configuration lives in `conf/app_conf.yaml`:
```yaml
stocks:
  uri: jdbc:mysql://localhost:3306/dmv
  user: user
  pass: pass

tweets:
  uri: mongodb://dmv_user:dmv_pass@127.0.0.1/dmv.tweets

output:
  uri: s3a://dmv/

sentiment:
  preprocess: true
```

Before integration, create the MinIO bucket `dmv` (via the MinIO console or `mc`).

## Running the pipeline

### 1) Ingest historical market data
Stocks:
```bash
python scripts/ingest_stocks.py --from 2021-01-01 --to 2021-06-30 --stock GOOGL --country united states
```

Crypto:
```bash
python scripts/ingest_stocks.py --from 2021-01-01 --to 2021-06-30 --stock bitcoin --crypto
```

### 2) Ingest tweets
```bash
python scripts/ingest_tweets.py \
  --from 2021-01-01 \
  --to 2021-06-30 \
  --topic GOOGL \
  --query-search "google OR alphabet" \
  --max_tweets 50000 \
  --batch_size 1000
```

This creates a MongoDB collection named `tweets_<topic>` (e.g., `tweets_GOOGL`).

### 3) Integrate and enrich with sentiment
Use the Spark entrypoint with the MinIO endpoint:
```bash
./entrypoint.sh 2021-01-01 2021-06-30 GOOGL --sentiment
```

Output is saved to:
```
s3a://dmv/GOOGL_2021-01-01_2021-30-06
```

## Analysis and visualization
The notebooks in `notebooks/` guide the preprocessing and exploration steps:
- `00_preprocessing_tweet.ipynb`
- `00_preprocessing_stock.ipynb`
- `01_preprocessing_aggregated.ipynb`
- `integrate.ipynb`
- `analyze.ipynb`

The typical workflow is:
1. Load integrated data from MinIO.
2. Aggregate by day: price returns, tweet counts, average sentiment.
3. Compute correlation and cross-correlation.
4. Run basic causality checks (e.g., Granger) where applicable.
5. Visualize relationships and annotate market events.

## Outputs
- Integrated dataset in MinIO (joined tweets + prices).
- Visualizations and correlation summaries in notebooks.
- Slides in `DMV_Biondi_Pierri.pptx`.

## Notes and limitations
- Tweet collection depends on scraping; results can vary over time.
- Sentiment is English-only and uses a pretrained model; non-English tweets are kept
  but sentiment may be missing.
- Price data from `investpy` can have gaps depending on the asset and market.

## Troubleshooting
- **Spark cannot connect to MinIO**: ensure `nginx` is running and port `9000` is mapped.
- **MongoDB auth errors**: confirm the `dmv_user` is created (see `docker-compose.yml`).
- **Missing bucket**: create bucket `dmv` in MinIO before running integration.
- **Investpy failures**: some tickers require exact names/country values.

## Next steps
Ideas to extend the project:
- Add more social signals (Reddit, news).
- Use intraday data for finer lead-lag analysis.
- Experiment with custom sentiment models and topic modeling.

