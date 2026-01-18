import logging
from datetime import datetime, timedelta
from time import sleep

from sqlalchemy import *

from access.database import Database
from utils.scraping_functions import get_coinmarketupdate, scrape_from_investing_website
from utils.setup import setup_logging, parse_realtime_args

STOCK_TO_EQUITY = {'GOOGL': 'google-inc', 'TSLA': 'tesla-motors'}  # TODO: put all the necessary pairs


class StockScraper(object):

    def __init__(self, _time, _interval, _stock, _scraping_fn):
        self.logger = logging.getLogger(__name__)
        self._time = _time
        self._interval = _interval
        self._stock = _stock
        self._scraping_fn = _scraping_fn
        self._db = Database('127.0.0.1', 'user', 'pass', 3306, 'dmv')

        self._stocks_table = self.create_table()

    def run(self):
        self.logger.info('Starting retrieving last [{}] update from web'.format(self._stock))
        end = datetime.now() + timedelta(seconds=self._time)
        while datetime.now() < end:
            connection = self._db.engine.connect()
            # retrieving value from web
            stock_value = self._scraping_fn(
                STOCK_TO_EQUITY[self._stock])  # investing html page wants equity, not stock name
            # preparing insert
            insert = self._stocks_table.insert().values(datetime=str(datetime.now()), stock=self._stock,
                                                        value=stock_value)
            connection.execute(insert)
            connection.close()
            # wait before next scrape
            sleep(self._interval)

    def create_table(self):
        engine = self._db.engine
        metadata = MetaData(engine)
        # Create a table with the appropriate Columns
        table = Table('realtime_stocks', metadata,
                      Column('datetime', String(255), primary_key=True, nullable=False),
                      # FIXME: which is a primary key candidate?
                      Column('stock', String(255)),
                      Column('value', String(255)))

        if not engine.dialect.has_table(engine, 'realtime_stocks'):  # If table don't exist, Create.
            # Implement the creation
            metadata.create_all()

        return table


if __name__ == '__main__':
    setup_logging(default_path='../../conf/logging.yml')

    delta, interval, stock, mode = parse_realtime_args()
    scraping_fn = scrape_from_investing_website if mode == 'html_scraper' else get_coinmarketupdate
    scraper = StockScraper(delta, interval, stock, scraping_fn)
    scraper.run()
