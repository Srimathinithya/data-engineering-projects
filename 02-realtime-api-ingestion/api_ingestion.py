import os
import sys
import logging
from datetime import datetime
import requests
from db_client import MongoDatabaseClient

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class RealtimeAPIIngestion:
    def __init__(self, api_url="http://127.0.0.1:5000/api/v1/rates"):
        self.api_url = api_url
        # Connect to MongoDB
        self.db = MongoDatabaseClient()

    def normalize_record(self, raw_record):
        """Normalizes inconsistent JSON fields into a standardized schema."""
        # 1. Resolve Hotel Name
        hotel_name = raw_record.get("hotel") or raw_record.get("HOTEL_NAME")
        if not hotel_name:
            logger.warning(f"Record skipped due to missing hotel name identifier: {raw_record}")
            return None

        # 2. Resolve Price and Currency
        price = None
        currency = "USD"
        
        if "cost" in raw_record:
            price = raw_record["cost"]
            currency = raw_record.get("currency", "USD")
        elif "pricing" in raw_record and isinstance(raw_record["pricing"], dict):
            price = raw_record["pricing"].get("amount")
            currency = raw_record["pricing"].get("currency", "USD")
        
        try:
            price = float(price) if price is not None else 0.0
        except ValueError:
            price = 0.0

        # 3. Resolve Date
        date_str = raw_record.get("date") or raw_record.get("check_in")
        if not date_str:
            date_str = datetime.today().strftime('%Y-%m-%d')

        # 4. Resolve Room Type / Class
        room_type = raw_record.get("room_class") or raw_record.get("type") or "Standard"

        # Return clean schema
        return {
            "hotel_name": hotel_name.strip(),
            "price": price,
            "currency": currency.upper(),
            "date": date_str,
            "room_type": room_type.strip(),
            "ingested_at": datetime.utcnow()
        }

    def run_pipeline(self):
        logger.info("Starting API Ingestion Pipeline...")
        page = 1
        limit = 3
        has_more = True
        total_normalized = 0
        total_upserted = 0

        while has_more:
            logger.info(f"Fetching API page {page}...")
            try:
                response = requests.get(
                    self.api_url, 
                    params={"page": page, "limit": limit},
                    timeout=5
                )
                
                if response.status_code != 200:
                    logger.error(f"API returned status code: {response.status_code}")
                    break
                
                payload = response.json()
                records = payload.get("data", [])
                
                if not records:
                    logger.info("No records found. Ingestion complete.")
                    break
                
                # Normalize raw records
                normalized_records = []
                for rec in records:
                    norm = self.normalize_record(rec)
                    if norm:
                        normalized_records.append(norm)

                total_normalized += len(normalized_records)
                
                # Load to Database
                upserted = self.db.upsert_records(normalized_records)
                total_upserted += upserted
                logger.info(f"Page {page}: Normalized {len(normalized_records)} and upserted {upserted} records.")

                # Handle pagination flow
                total_pages = payload.get("total_pages", page)
                if page >= total_pages:
                    has_more = False
                else:
                    page += 1

            except requests.exceptions.ConnectionError:
                logger.error("Could not connect to Mock API Server! Please ensure 'mock_api_server.py' is running.")
                logger.info("Simulating pipeline execution with inline mockup fallback...")
                self._run_fallback()
                break
            except Exception as e:
                logger.error(f"Error during execution loop: {e}")
                break
                
        logger.info(f"Ingestion completed. Total normalized: {total_normalized}, Total upserted in DB: {total_upserted}")

    def _run_fallback(self):
        fallback_data = [
            {"hotel": "Fallback Ocean View Resort", "cost": 199.99, "currency": "USD", "date": "2026-05-22", "room_class": "Deluxe"},
            {"HOTEL_NAME": "Fallback Mountain View Lodge", "pricing": {"amount": 250.00, "currency": "USD"}, "check_in": "2026-05-22", "type": "Suite"}
        ]
        normalized = [self.normalize_record(r) for r in fallback_data if self.normalize_record(r)]
        upserted = self.db.upsert_records(normalized)
        logger.info(f"Fallback Execution Finished. Upserted: {upserted} records.")

if __name__ == '__main__':
    pipeline = RealtimeAPIIngestion()
    pipeline.run_pipeline()
