import os
import logging
from pymongo import MongoClient, ASCENDING

logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27018/")
MONGO_DB = os.getenv("MONGO_DB", "student_db")

class Database:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[MONGO_DB]
        self.collection = self.db["students"]
        self._ensure_indexes()

    def _ensure_indexes(self):
        try:
            # 1. Unique index on student_id
            self.collection.create_index("student_id", unique=True)
            # 2. Performance index on department (supporting queries filter by department)
            self.collection.create_index("department")
            # 3. Index on email to support email searches
            self.collection.create_index("email")
            logger.info("MongoDB indexing initialized for students collection.")
        except Exception as e:
            logger.error(f"Error ensuring indexes: {e}")

db_client = Database()
