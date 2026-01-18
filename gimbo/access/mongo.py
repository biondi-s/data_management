from pymongo import MongoClient


class MongoDB(object):

    def __init__(self, host, port, user, password, db_name, collection):
        self._connection = MongoClient(host, port, username=user, password=password)
        self.db_name = db_name
        self.collection_name = collection

    def insert(self, data):

        db = self._connection.get_database(self.db_name)
        _collection = db.get_collection(self.collection_name)

        if hasattr(data, "__len__"):
            if len(data) > 0:
                _collection.insert_many(data)
        else:
            _collection.insert_one(data)