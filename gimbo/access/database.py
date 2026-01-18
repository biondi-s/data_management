from sqlalchemy import create_engine


class Database(object):
    def __init__(self, _host, _user, _pass, _port, _name):
        self._engine = create_engine(f"mysql+pymysql://{_user}:{_pass}@{_host}/{_name}")

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    @property
    def engine(self):
        return self._engine

    def close(self):
        self._conn.dispose()
