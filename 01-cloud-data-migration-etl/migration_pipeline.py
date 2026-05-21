import os
import sys
import logging
from datetime import datetime
import pandas as pd
from pymongo import MongoClient
import psycopg2
import boto3
from botocore.client import Config
import config

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('migration.log')
    ]
)
logger = logging.getLogger(__name__)

class CloudDataMigrationETL:
    def __init__(self):
        logger.info("Initializing ETL & Migration Pipeline...")
        self.s3_client = self._get_s3_client()
        self.mongo_client = MongoClient(config.MONGODB_URI)
        self.mongo_db = self.mongo_client[config.MONGODB_DB]
        self._init_postgres()

    def _get_s3_client(self):
        try:
            return boto3.client(
                's3',
                aws_access_key_id=config.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
                region_name=config.AWS_REGION,
                endpoint_url=config.S3_ENDPOINT_URL,
                config=Config(signature_version='s3v4')
            )
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {e}")
            return None

    def _init_postgres(self):
        try:
            conn = psycopg2.connect(
                host=config.POSTGRES_HOST,
                port=config.POSTGRES_PORT,
                database=config.POSTGRES_DB,
                user=config.POSTGRES_USER,
                password=config.POSTGRES_PASSWORD
            )
            cursor = conn.cursor()
            # Create a target schema for hospitality market data
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_rates (
                    id SERIAL PRIMARY KEY,
                    hotel_name VARCHAR(255) NOT NULL,
                    source_provider VARCHAR(50) NOT NULL, -- StorTrack, FareTrack, LAR
                    date DATE NOT NULL,
                    room_type VARCHAR(100),
                    price NUMERIC(10, 2),
                    available BOOLEAN,
                    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT unique_rate_source UNIQUE(hotel_name, source_provider, date, room_type)
                );
            """)
            conn.commit()
            cursor.close()
            conn.close()
            logger.info("PostgreSQL target table 'hotel_rates' initialized successfully.")
        except Exception as e:
            logger.warning(f"PostgreSQL initialization failed (Ensure DB is running): {e}")

    def create_mock_s3_bucket_and_data(self):
        """Creates the bucket and uploads mock data to MinIO/S3 if it doesn't exist."""
        if not self.s3_client:
            logger.warning("S3 client is not available. Skipping bucket creation.")
            return False
        
        try:
            # Create Bucket
            self.s3_client.create_bucket(Bucket=config.S3_BUCKET_NAME)
            logger.info(f"S3 Bucket '{config.S3_BUCKET_NAME}' created or verified.")

            # Create mock data
            mock_records = [
                {"hotel_name": "Grand Plaza", "source_provider": "StorTrack", "date": "2026-05-22", "room_type": "Deluxe", "price": 120.50, "available": True},
                {"hotel_name": "Ocean View", "source_provider": "FareTrack", "date": "2026-05-22", "room_type": "Suite", "price": 250.00, "available": True},
                {"hotel_name": "Sunset Motel", "source_provider": "LAR", "date": "2026-05-22", "room_type": "Standard", "price": 75.00, "available": False},
                {"hotel_name": "Grand Plaza", "source_provider": "StorTrack", "date": "2026-05-23", "room_type": "Deluxe", "price": 125.00, "available": True},
            ]
            df = pd.DataFrame(mock_records)
            csv_data = df.to_csv(index=False)
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=config.S3_BUCKET_NAME,
                Key="raw/2026-05-22/hospitality_rates.csv",
                Body=csv_data
            )
            logger.info("Uploaded mock data files to S3.")
            return True
        except Exception as e:
            logger.warning(f"Skipping S3 upload: {e}")
            return False

    def validate_schema(self, df: pd.DataFrame) -> bool:
        """Validates that all necessary columns are present in the DataFrame."""
        required_cols = {"hotel_name", "source_provider", "date", "room_type", "price", "available"}
        if not required_cols.issubset(df.columns):
            logger.error(f"Schema Validation Failed. Missing columns: {required_cols - set(df.columns)}")
            return False
        logger.info("Schema Validation Succeeded.")
        return True

    def run_etl(self, s3_key: str):
        """Runs the complete extract, transform, and load pipeline."""
        logger.info(f"Starting ETL execution for key: {s3_key}")
        
        # 1. Extraction Phase
        try:
            if self.s3_client:
                response = self.s3_client.get_object(Bucket=config.S3_BUCKET_NAME, Key=s3_key)
                df = pd.read_csv(response['Body'])
                logger.info(f"Extracted {len(df)} records from S3.")
            else:
                # Fallback to local files if S3 isn't active
                logger.warning("Using local mock fallback data for execution.")
                mock_records = [
                    {"hotel_name": "Local Palace", "source_provider": "StorTrack", "date": "2026-05-22", "room_type": "Deluxe", "price": 110.00, "available": True},
                    {"hotel_name": "Beachfront Inn", "source_provider": "FareTrack", "date": "2026-05-22", "room_type": "Suite", "price": 210.00, "available": True}
                ]
                df = pd.DataFrame(mock_records)
        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            return

        # 2. Transformation Phase
        if not self.validate_schema(df):
            return

        # Data Cleaning
        df['date'] = pd.to_datetime(df['date']).dt.date
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        df['available'] = df['available'].astype(bool)
        
        # Partitioning/Chunking Logic (Simulating batch partitioning)
        batch_size = 1000
        total_rows = len(df)
        
        for start_idx in range(0, total_rows, batch_size):
            batch_df = df.iloc[start_idx : start_idx + batch_size]
            logger.info(f"Processing partition chunk {start_idx // batch_size + 1} ({len(batch_df)} rows)...")

            # 3. Load Phase - PostgreSQL (RDBMS warehouse for structure/BI)
            self._load_to_postgres(batch_df)

            # 4. Load Phase - MongoDB (Document Store for flexible downstream consumption)
            self._load_to_mongodb(batch_df)

        logger.info("ETL cycle completed successfully.")

    def _load_to_postgres(self, df: pd.DataFrame):
        try:
            conn = psycopg2.connect(
                host=config.POSTGRES_HOST,
                port=config.POSTGRES_PORT,
                database=config.POSTGRES_DB,
                user=config.POSTGRES_USER,
                password=config.POSTGRES_PASSWORD
            )
            cursor = conn.cursor()
            
            # Upsert (Delta Load strategy to prevent duplicates)
            insert_query = """
                INSERT INTO hotel_rates (hotel_name, source_provider, date, room_type, price, available)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (hotel_name, source_provider, date, room_type) 
                DO UPDATE SET 
                    price = EXCLUDED.price,
                    available = EXCLUDED.available,
                    extracted_at = CURRENT_TIMESTAMP;
            """
            
            records_to_insert = df.to_records(index=False)
            cursor.executemany(insert_query, [tuple(r) for r in records_to_insert])
            conn.commit()
            logger.info(f"Loaded {len(df)} records into PostgreSQL table 'hotel_rates'.")
            cursor.close()
            conn.close()
        except Exception as e:
            logger.warning(f"Unable to write to PostgreSQL: {e}")

    def _load_to_mongodb(self, df: pd.DataFrame):
        try:
            records = df.to_dict(orient='records')
            # Normalize records for MongoDB (serialize timestamp/date objects)
            for r in records:
                r['date'] = datetime.combine(r['date'], datetime.min.time())
                r['updated_at'] = datetime.utcnow()

            # Upsert into MongoDB
            collection = self.mongo_db['rates']
            for r in records:
                collection.update_one(
                    {
                        "hotel_name": r["hotel_name"],
                        "source_provider": r["source_provider"],
                        "date": r["date"],
                        "room_type": r["room_type"]
                    },
                    {"$set": r},
                    upsert=True
                )
            logger.info(f"Upserted {len(records)} records into MongoDB collection 'rates'.")
        except Exception as e:
            logger.warning(f"Unable to write to MongoDB: {e}")

if __name__ == '__main__':
    pipeline = CloudDataMigrationETL()
    # Create mock s3 space if local Minio is running
    pipeline.create_mock_s3_bucket_and_data()
    # Execute the ETL pipeline
    pipeline.run_etl("raw/2026-05-22/hospitality_rates.csv")
