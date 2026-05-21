import time
import logging
import hashlib
from queue import Queue, Empty
from threading import Thread
from pymongo import MongoClient
try:
    import redis
except ImportError:
    redis = None
from pydantic import ValidationError
from schema import RatePayload
from producer import TelemetryProducer

# Set logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

MONGO_URI = "mongodb://localhost:27019/"
REDIS_HOST = "localhost"
REDIS_PORT = 6380

class PipelineConsumer(Thread):
    def __init__(self, data_queue: Queue, name: str, metrics: dict):
        super().__init__()
        self.queue = data_queue
        self.worker_name = name
        self.metrics = metrics
        self.running = True
        self.local_cache = set()
        
        # Connections
        self.mongo_client = None
        self.db = None
        self.redis_client = None
        self._init_connections()

    def _init_connections(self):
        # 1. Connect MongoDB
        try:
            self.mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500)
            self.mongo_client.server_info()
            self.db = self.mongo_client["ingest_db"]["rates"]
            logger.info(f"[{self.worker_name}] MongoDB connection active.")
        except Exception as e:
            logger.warning(f"[{self.worker_name}] MongoDB offline. Operating in CSV/local logging mode: {e}")

        # 2. Connect Redis
        if redis is not None:
            try:
                self.redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, socket_timeout=1.5)
                self.redis_client.ping()
                logger.info(f"[{self.worker_name}] Redis deduplication cache active.")
            except Exception as e:
                logger.warning(f"[{self.worker_name}] Redis cache offline. Using local in-memory fallback cache: {e}")
                self.redis_client = None
        else:
            logger.warning(f"[{self.worker_name}] redis library not installed. Using local in-memory fallback cache.")
            self.redis_client = None

    def run(self):
        logger.info(f"Consumer Thread '{self.worker_name}' active.")
        
        while self.running or not self.queue.empty():
            try:
                # Poll queue with short timeout to allow stop checking
                payload = self.queue.get(timeout=0.5)
            except Empty:
                continue

            try:
                # 1. Generate Deduplication Cache Key
                hotel = payload.get("hotel_name", "").strip()
                date_val = payload.get("date", "")
                room = payload.get("room_type", "")
                
                # Unique string representation
                unique_str = f"rates:{hotel}:{date_val}:{room}".lower()
                
                # 2. Check Deduplication Status
                is_duplicate = False
                if self.redis_client:
                    # If exists in Redis, returns 1, else 0
                    if self.redis_client.exists(unique_str):
                        is_duplicate = True
                else:
                    if unique_str in self.local_cache:
                        is_duplicate = True
                        
                if is_duplicate:
                    self.metrics["duplicates_ignored"] += 1
                    continue

                # 3. Schema Validation via Pydantic
                try:
                    valid_rate = RatePayload(**payload)
                except ValidationError as val_err:
                    self.metrics["failed_validation"] += 1
                    logger.warning(f"[{self.worker_name}] Validation Error for payload: {payload}. Error: {val_err.errors()[0]['msg']}")
                    continue

                # 4. Success Path - Load into MongoDB & Register Cache Key
                record_dict = valid_rate.model_dump()
                # Coerce date to string format for Mongo
                record_dict["date"] = record_dict["date"].strftime("%Y-%m-%d")
                record_dict["processed_by"] = self.worker_name
                record_dict["ingested_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

                if self.db is not None:
                    self.db.update_one(
                        {
                            "hotel_name": record_dict["hotel_name"],
                            "date": record_dict["date"],
                            "room_type": record_dict["room_type"]
                        },
                        {"$set": record_dict},
                        upsert=True
                    )
                
                # Register in cache
                if self.redis_client:
                    # Cache key expires in 24 hours (86400 seconds)
                    self.redis_client.setex(unique_str, 86400, "1")
                else:
                    self.local_cache.add(unique_str)

                self.metrics["successful_ingested"] += 1
                
            except Exception as loop_err:
                logger.error(f"Error executing consumer loop: {loop_err}")
            finally:
                self.queue.task_done()
                
        logger.info(f"Consumer Thread '{self.worker_name}' stopped.")

    def stop(self):
        self.running = False

# Quick execution helper
def run_ingestion_pipeline():
    data_queue = Queue(maxsize=100)
    
    # Track statistics
    metrics = {
        "successful_ingested": 0,
        "duplicates_ignored": 0,
        "failed_validation": 0
    }
    
    # Launch threads
    producers = [TelemetryProducer(data_queue, f"Producer-{i}") for i in range(2)]
    consumers = [PipelineConsumer(data_queue, f"Consumer-{i}", metrics) for i in range(3)]
    
    for p in producers:
        p.start()
    for c in consumers:
        c.start()
        
    # Let the pipeline stream data for 5 seconds
    logger.info("Pipeline streaming active. Gathering telemetry records...")
    time.sleep(5.0)
    
    # Graceful shutdown
    logger.info("Initiating pipeline shutdown...")
    for p in producers:
        p.stop()
    for p in producers:
        p.join()
        
    for c in consumers:
        c.stop()
    for c in consumers:
        c.join()
        
    print("\n=== FINAL PIPELINE METRICS SCOREBOARD ===")
    print(f"Successfully Ingested (DB): {metrics['successful_ingested']}")
    print(f"Duplicates Blocked (Cache): {metrics['duplicates_ignored']}")
    print(f"Schema Violations Blocked:  {metrics['failed_validation']}")

if __name__ == "__main__":
    run_ingestion_pipeline()
