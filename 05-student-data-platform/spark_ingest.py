import os
import sys
import logging
from pymongo import MongoClient
import pandas as pd

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27018/")
MONGO_DB = os.getenv("MONGO_DB", "student_db")

def create_mock_csv():
    # Helper to generate student enrollment uploads
    data = [
        {"student_id": 5001, "name": "Mark Miller", "email": "mark@univ.edu", "department": "Computer Science", "enrollment_year": 2024},
        {"student_id": 5002, "name": "Sophia Lane", "email": "sophia@univ.edu", "department": "Mechanical Engineering", "enrollment_year": 2024},
        {"student_id": 5003, "name": "James Vance", "email": "james@univ.edu", "department": "Physics", "enrollment_year": 2025},
        {"student_id": 5004, "name": "Lily Evans", "email": "lily@univ.edu", "department": "Computer Science", "enrollment_year": 2026}
    ]
    df = pd.DataFrame(data)
    df.to_csv("enrollment_uploads.csv", index=False)
    logger.info("Generated sample enrollment_uploads.csv for bulk processing.")

def main():
    create_mock_csv()
    
    # Attempt to initialize Spark for ETL
    try:
        from pyspark.sql import SparkSession
        spark = SparkSession.builder \
            .appName("StudentBulkIngest") \
            .config("spark.mongodb.write.connection.uri", f"{MONGO_URI}{MONGO_DB}.students") \
            .getOrCreate()
        logger.info("PySpark session established. (Bulk Ingest module ready)")
        
        # In a real environment, you would use:
        # df = spark.read.csv("enrollment_uploads.csv", header=True, inferSchema=True)
        # df.write.format("mongodb").mode("append").save()
        spark.stop()
    except Exception as e:
        logger.info(f"Local Spark not initialized: {e}. Executing parallel bulk loading using Pandas/PyMongo.")

    # Optimized PyMongo fallback
    try:
        client = MongoClient(MONGO_URI)
        db = client[MONGO_DB]
        collection = db["students"]
        
        df = pd.read_csv("enrollment_uploads.csv")
        records = df.to_dict(orient="records")
        
        inserted_count = 0
        for record in records:
            # Idempotent load: skip if already exists, else insert
            res = collection.update_one(
                {"student_id": int(record["student_id"])},
                {"$setOnInsert": {
                    "student_id": int(record["student_id"]),
                    "name": record["name"],
                    "email": record["email"],
                    "department": record["department"],
                    "enrollment_year": int(record["enrollment_year"]),
                    "courses": []
                }},
                upsert=True
            )
            if res.upserted_id:
                inserted_count += 1
                
        logger.info(f"Bulk ingestion completed. Upserted {inserted_count} new student profiles.")
        client.close()
    except Exception as err:
        logger.error(f"Bulk ingestion failed: {err}")

if __name__ == "__main__":
    main()
