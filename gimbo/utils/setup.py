import argparse
import logging.config
import os
import datetime

import yaml


def load_conf(path: str) -> yaml:
    if os.path.exists(path):
        print('path exist')
        with open(path, 'rt') as f:
            config = yaml.safe_load(f.read())
            return config


def integration_parser():
    argparser = argparse.ArgumentParser(
        description='''Script to integrate tweets and stocks based on a topic and a date range''')
    argparser.add_argument('--from', type=lambda s: datetime.datetime.strptime(s, '%Y-%m-%d'), help='from', required=True)
    argparser.add_argument('--to', type=lambda s: datetime.datetime.strptime(s, '%Y-%m-%d'), help='to', required=True)
    argparser.add_argument('--topic', type=str, required=True,
                           help='key which will be part of collection name'),
    argparser.add_argument('--sentiment', dest='sentiment', action='store_true')
    argparser.add_argument('--no-sentiment', dest='sentiment', action='store_false')
    argparser.set_defaults(crypto=False)
    return argparser


def tweet_parser():
    argparser = argparse.ArgumentParser(
        description='''Script to retrieve historical tweets''')
    argparser.add_argument('--from', type=str, help='from', required=True)
    argparser.add_argument('--to', type=str, help='to', required=True)
    argparser.add_argument('--topic', type=str, required=True,
                           help='key which will be part of collection name'),
    argparser.add_argument('--query-search', type=str, help='argument of interest to search about.')
    argparser.add_argument('--username', type=str, help='tweet author')
    argparser.add_argument('--max_tweets', type=int, help='maximum number of tweets to be retrieved',
                           default=9999999999)
    argparser.add_argument('--batch_size', type=int, help='number of tweets to be flushed together into db',
                           default=1000)
    return argparser


def historic_parser():
    argparser = argparse.ArgumentParser(
        description='''Script to retrieve historical stocks data''')
    argparser.add_argument('--from', type=str, help='from')
    argparser.add_argument('--to', type=str, help='to')
    argparser.add_argument('--stock', type=str, help='stock to retrieve. \
                               the currency_pair will be used only for the investing.com scraper')
    argparser.add_argument('--crypto', dest='crypto', action='store_true')
    argparser.add_argument('--no-crypto', dest='crypto', action='store_false')
    argparser.set_defaults(crypto=False)
    argparser.add_argument('--country', type=str, help='market country of the stock')

    return argparser


def parser():
    argparser = argparse.ArgumentParser(
        description='''Script to retrieve last stocks update''')
    argparser.add_argument('--interval', type=float, default=1,
                           help='specify the timing in between the requests in seconds')
    argparser.add_argument('--delta', type=int, default=30, help='amount of seconds to execute script')
    argparser.add_argument('--stock', type=str, help='stock to scrape')
    argparser.add_argument('--mode', type=str, default='html_scraper', help='scraping function to use: 1 for html scraping from investing.com,\
                                2 for use the coinmarketapi')
    return argparser


def setup_logging(
        default_path='logging.yml'
):
    """Setup logging configuration"""

    if os.path.exists(default_path):
        with open(default_path, 'rt') as f:
            config = yaml.safe_load(f.read())
        logging.config.dictConfig(config)
    else:
        logging.getLogger("snscrape").setLevel(logging.WARN)
        logging.basicConfig(level=logging.INFO)


def parse_integration_args():
    args = dict(integration_parser().parse_args()._get_kwargs())
    return args['from'], args['to'], args['topic'], args['sentiment']

def parse_tweet_args():
    args = dict(tweet_parser().parse_args()._get_kwargs())
    return args['from'], args['to'], args['topic'], args['query_search'], args['username'], args['max_tweets'], args[
        'batch_size']


def parse_historical_args():
    args = dict(historic_parser().parse_args()._get_kwargs())
    return args['from'], args['to'], args['stock'], args['crypto'], args['country']


def parse_realtime_args():
    args = dict(parser().parse_args()._get_kwargs())
    return args['delta'], args['interval'], args['stock'], args['mode']
