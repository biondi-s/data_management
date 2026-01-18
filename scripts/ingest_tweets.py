import datetime as dt
import logging
from multiprocessing import Pool


import sys
import os

sys.path.append(os.path.join(os.path.abspath(os.path.dirname(__file__)), '..'))

from gimbo.access.mongo import MongoDB
from gimbo.tweets import tweet
from gimbo.utils.setup import setup_logging, parse_tweet_args

logger = logging.getLogger(__name__)
DATE_FORMAT = "%Y-%m-%d"





def ingest(args):
    # TODO: make db properties configurable in a file
    _topic = args[0]
    args = args[1:]
    print(args)
    db = MongoDB('localhost', 27017, "root", "example", "dmv", f"tweets_{_topic}")
    scraper = tweet.TweetScraper(db)
    logger.info(f"Starting tweet scraper with args: {args}")
    scraper.run(*args)


def run(_from, _to, topic, query_search, username, max_tweets, batch_size):
    from_date = dt.datetime.strptime(_from, DATE_FORMAT)
    to_date = dt.datetime.strptime(_to, DATE_FORMAT)

    slots = compute_slots(from_date, to_date, 15)

    # run each slot in parallel
    arguments = [[topic, _start, _end, query_search, username, max_tweets, batch_size] for _start, _end in slots]
    pool = Pool(processes=len(arguments))
    pool.map(ingest, arguments)


def compute_slots(start_date, end_date, interval):
    slots = []
    delta = end_date - start_date
    n = int(round(delta.days / interval))
    for i in range(n):
        if i == 0:
            slots.append((start_date.date().strftime(DATE_FORMAT),
                          (start_date + dt.timedelta(days=interval)).date().strftime(DATE_FORMAT)))
            continue
        _new_start = start_date + dt.timedelta(days=interval * i + i * 1)
        _new_end = _new_start + dt.timedelta(days=interval)
        if (_new_end - end_date).days > 0:
            _new_end = end_date
        slots.append((_new_start.date().strftime(DATE_FORMAT), _new_end.date().strftime(DATE_FORMAT)))
    return slots


if __name__ == '__main__':
    setup_logging(default_path='../conf/logging.yml')
    _from, _to, topic, query_search, username, max_tweets, batch_size = parse_tweet_args()
    run(_from, _to, topic, query_search, username, max_tweets, batch_size)
