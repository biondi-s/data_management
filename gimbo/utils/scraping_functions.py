import logging
from functools import wraps

import investpy
import requests
from bs4 import BeautifulSoup as soup

logger = logging.getLogger(__name__)
header = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/50.0.2661.75 "
                  "Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}


def handle_request(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except (ConnectionError, TimeoutError):
            logger.error('Cannot connect to server through the API')
        except requests.HTTPError as e:
            logger.error('HTTP Error: {}'.format(e))

    return decorated


@handle_request
def get_coinmarketupdate(_type, *args):
    logger.info('getting update..')
    bitcoin_api_url = 'https://api.coinmarketcap.com/v1/ticker/{}/'.format(_type)
    response = requests.get(bitcoin_api_url)
    json = response.json()[0]
    return json


@handle_request
def scrape_from_investing_website(_stock):
    page = requests.get('https://www.investing.com/equities/{}'.format(_stock), headers=header)
    parser = soup(page.content, 'html.parser')
    last_update = parser.find('span', {'id': 'last_last'})
    if last_update is not None:
        last_update = last_update.text
    else:
        last_update = ''
    logger.info('LAST UPDATE for [{}] ------------> [{}]'.format(_stock, last_update))
    return last_update


def get_historical_data(_stock, _country, _from, _to):
    return investpy.get_stock_historical_data(stock=_stock,
                                              country=_country,
                                              from_date=_from,
                                              to_date=_to)


def get_crypto_historical_data(_stock, _from, _to):
    return investpy.get_crypto_historical_data(crypto=_stock,
                                               from_date=_from,
                                               to_date=_to)
