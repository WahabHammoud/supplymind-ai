import os
from typing import Optional

from pymongo import MongoClient
from pymongo.database import Database


_client: Optional[MongoClient] = None


def _normalized_uri() -> str:
    uri = os.getenv("MONGO_URI", "").strip()
    if uri and "://" not in uri:
        uri = f"mongodb://{uri}"
    return uri


def get_db() -> Optional[Database]:
    global _client
    uri = _normalized_uri()
    db_name = os.getenv("MONGO_DB_NAME", "supplymind_db")
    if not uri:
        return None
    if _client is None:
        _client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    return _client[db_name]


def get_mongo_client() -> Optional[MongoClient]:
    """
    Get MongoDB client instance
    """
    global _client
    uri = _normalized_uri()
    if not uri:
        return None
    if _client is None:
        _client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    return _client


def mongodb_healthy() -> bool:
    db = get_db()
    if db is None:
        return False
    try:
        db.client.admin.command("ping")
        return True
    except Exception:
        return False
