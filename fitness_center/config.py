"""MongoDB client creation and application constants."""

import os

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

DEFAULT_DB_NAME = "fitness_center_management"


def create_client() -> MongoClient:
    """Return a MongoClient, falling back to mongomock when requested."""
    if os.getenv("MONGO_USE_MOCK") == "1":
        from mongomock import MongoClient as MockMongoClient

        print("Using mock MongoDB instance for this session.")
        return MockMongoClient()

    mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)

    try:
        client.admin.command("ping")
    except ServerSelectionTimeoutError as exc:
        raise RuntimeError(
            "MongoDB server is not reachable. Start MongoDB or set MONGO_USE_MOCK=1 for a demo session."
        ) from exc

    return client
