
import sys
import os

sys.path.append(os.path.join(os.path.abspath(os.path.dirname(__file__)), '..'))

from gimbo.access.database import Database
from gimbo.stocks.historical import HistoricalStockScraper
from gimbo.utils.setup import setup_logging, parse_historical_args

if __name__ == '__main__':
    setup_logging(default_path='../conf/logging.yml')

    db = Database('127.0.0.1', 'user', 'pass', 3306, 'dmv')
    _from, _to, _stock, _crypto, _country = parse_historical_args()
    print( _from, _to, _stock, _crypto, _country)
    scraper = HistoricalStockScraper(db, _from, _to, _stock, _crypto, _country)
    scraper.run()