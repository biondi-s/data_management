import logging

import snscrape.modules.twitter as twitter

from ..access.mongo import MongoDB
from ..utils.setup import setup_logging, parse_tweet_args


class TweetScraper(object):

    def __init__(self, database: MongoDB):
        self.logger = logging.getLogger(__name__)
        self._db = database

    def run(self, _from, _to, _query_search, _username, _max_tweets, _batch_size):

        tweets = []
        progressing = 0

        from_clause = f"since:{_from}"
        to_clause = f"until:{_to}" if _to else ''
        search_clause = _query_search if _query_search else ''
        user_clause = f"from:{_username}" if _username else ''

        query = f"{search_clause} {user_clause} {from_clause} {to_clause}"
        print(query)

        for i, tweet in enumerate(
                twitter.TwitterSearchScraper(query).get_items()):

            if i > _max_tweets:
                break

            tweets.append(self.process(tweet))

            if i % _batch_size == 0 and i != 0:
                self._db.insert(tweets)
                progressing += len(tweets)
                tweets = []
                self.logger.info(f"ingested tweets: {progressing}")
                continue

        self._db.insert(tweets)
        self.logger.info("ended importing tweets")

    @staticmethod
    def process(tweet):
        return {
            'date': tweet.date,
            'id': tweet.id,
            'content': tweet.content,
            'user': {
                'username': tweet.user.username,
                'followers': tweet.user.followersCount,
                'location': tweet.user.location
            },
            'statistics': {
                'likeCount': tweet.likeCount,
                'retweetCount': tweet.retweetCount,
                'repliesCount': tweet.replyCount,
                'quoteCount': tweet.quoteCount
            },
            'location': {
                'coordinates': {
                    'longitude': tweet.coordinates.longitude if tweet.coordinates else None,
                    'latitude': tweet.coordinates.latitude if tweet.coordinates else None
                },
                'place': tweet.place
            },
            'lang': tweet.lang
        }


if __name__ == '__main__':
    setup_logging(default_path='../../conf/logging.yml')

    _from, _to, query_search, username, max_tweets, batch_size = parse_tweet_args()
    db = MongoDB('localhost', 27017, "dmv_user", "dmv_pass", "dmv", "tweets")
    scraper = TweetScraper(db)
    scraper.run(_from, _to, query_search, username, max_tweets, batch_size)
