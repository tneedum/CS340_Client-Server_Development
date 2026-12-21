"""Create and read animal records in MongoDB with PyMongo."""

import logging
from collections.abc import Mapping

from bson.errors import BSONError
from pymongo import MongoClient
from pymongo.errors import PyMongoError


logger = logging.getLogger(__name__)


class AnimalShelter:
    """Provide reusable access to a MongoDB animal collection."""

    def __init__(
        self,
        username,
        password,
        host="localhost",
        port=27017,
        database="aac",
        collection="animals",
        auth_source="admin",
    ):
        # Authenticate where aacuser was created and select the data collection.
        self.client = MongoClient(
            host=host,
            port=port,
            username=username,
            password=password,
            authSource=auth_source,
            serverSelectionTimeoutMS=5000,
        )
        self.database = self.client[database]
        self.collection = self.database[collection]

    def create(self, document):
        """Insert one mapping and return True when MongoDB acknowledges it."""
        if not isinstance(document, Mapping):
            logger.error("Create requires a mapping of fields to values.")
            return False

        try:
            # PyMongo can add an _id to the input, so give it a copy.
            return self.collection.insert_one(dict(document)).acknowledged
        except (PyMongoError, BSONError, TypeError, ValueError, OverflowError) as error:
            logger.error("Could not insert the animal record: %s", error)
            return False

    def read(self, query):
        """Return matching records as a list, or an empty list on failure."""
        if not isinstance(query, Mapping):
            logger.error("Read requires a mapping of fields to search values.")
            return []

        try:
            # Iterating here also catches errors raised while fetching results.
            with self.collection.find(dict(query)) as cursor:
                return list(cursor)
        except (PyMongoError, BSONError, TypeError, ValueError, OverflowError) as error:
            logger.error("Could not read animal records: %s", error)
            return []
