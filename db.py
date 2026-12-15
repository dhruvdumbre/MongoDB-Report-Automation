# create the collections
from pymongo import MongoClient

import config

_clients = {} #we reuse connections instead of opening  a new one everytime

def _get_demo_db():
    if "demo" not in _clients:
        import mongomock
        from seed import seed_database

        db = mongomock.MongoClient()[config.DB_NAME]
        seed_database(db)
        _clients["demo"] = db
    return _clients["demo"]

def get_db(admin = False):
    if config.DEMO_MODE:
        return _get_demo_db()

    uri = config.MONGO_ADMIN_URI if admin else config.MONGO_URI
    if not uri:
        raise RuntimeError("Database Uri not set. Copy .env.example to .env first.")
    if admin not in _clients:
        _clients[admin] = MongoClient(uri, serverSelectionTimeoutMS=5000)
    return _clients[admin][config.DB_NAME]