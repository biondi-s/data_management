import logging
import sys

from ..utils.scraping_functions import get_historical_data, get_crypto_historical_data


class HistoricalStockScraper(object):

    def __init__(self, _db, _from, _to, _stock, _crypto, _country):
        self.logger = logging.getLogger(__name__)
        self._crypto = _crypto
        self._from = _from
        self._to = _to
        self._stock = _stock
        self._country = _country
        self._db = _db

    def run(self):
        self.logger.info(
            'Starting retrieving historical stock data [{} - {} - {} - {}] from web'.format(self._from, self._to, self._stock,
                                                                                            self._country))
        try:
            connection = self._db.engine.connect()
            if self._crypto:
                data = get_crypto_historical_data(self._stock, self._from, self._to)
            else:
                data = get_historical_data(self._stock, self._country, self._from, self._to)
            data['stock'] = self._stock
            self.logger.info("Writing data to database")
            data.to_sql(con=connection, name='stocks', if_exists='append')
        except ValueError as e:
            self.logger.error("Unexpected error ", e)
            sys.exit(1)
