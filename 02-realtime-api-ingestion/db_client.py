import logging
from pymongo import MongoClient, ASCENDING

logger = logging.getLogger(__name__)

class MongoDatabaseClient:
    def __init__(self, uri="mongodb://localhost:27017/", db_name="realtime_ingestion"):
        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=2000)
            # Verify connection
            self.client.server_info()
            self.db = self.client[db_name]
            self.collection = self.db["normalized_rates"]
            self._ensure_indexes()
            logger.info("Successfully connected to MongoDB and verified indexes.")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            self.client = None
            self.db = None
            self.collection = None

    def _ensure_indexes(self):
        """Creates unique indexes to enforce deduplication."""
        if self.collection is not None:
            # We want rates to be unique by hotel_name, date, and room_type
            self.collection.create_index(
                [
                    ("hotel_name", ASCENDING),
                    ("date", ASCENDING),
                    ("room_type", ASCENDING)
                ],
                unique=True
            )
            logger.info("Unique index created/verified on (hotel_name, date, room_type).")

    def upsert_records(self, records):
        """Idempotently updates/inserts a batch of normalized records."""
        if self.collection is None:
            logger.warning("MongoDB is offline. Skipping storage.")
            return 0
        
        upserted_count = 0
        for record in records:
            try:
                result = self.collection.update_one(
                    {
                        "hotel_name": record["hotel_name"],
                        "date": record["date"],
                        "room_type": record["room_type"]
                    },
                    {"$set": record},
                    upsert=True
                )
                if result.upserted_id or result.modified_count > 0:
                    upserted_count += 1
            except Exception as e:
                logger.error(f"Failed to upsert record {record}: {e}")
        return upserted_count
