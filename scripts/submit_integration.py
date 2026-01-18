import sys
import os

sys.path.append(os.path.join(os.path.abspath(os.path.dirname(__file__)), '..'))


from gimbo.integration.integrate import Integrator
from gimbo.utils.setup import setup_logging, parse_integration_args, load_conf

if __name__ == '__main__':

    setup_logging(default_path='conf/logging.yml')

    app_conf = load_conf(path='conf/app_conf.yaml')

    start_date, end_date, topic, make_sentiment = parse_integration_args()

    integrator = Integrator(app_conf, make_sentiment=make_sentiment)
    integrator.integrate(start_date, end_date, topic)
