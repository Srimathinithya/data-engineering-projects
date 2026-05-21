import time
import random
import logging
from queue import Queue
from threading import Thread

logger = logging.getLogger(__name__)

class TelemetryProducer(Thread):
    def __init__(self, data_queue: Queue, name: str):
        super().__init__()
        self.queue = data_queue
        self.worker_name = name
        self.running = True

    def run(self):
        logger.info(f"Producer Thread '{self.worker_name}' started.")
        
        sample_hotels = ["Grand Plaza", "Ocean View Resorts", "Sunset Inn", "Alpine Lodge"]
        sample_rooms = ["Standard", "Deluxe", "Suite"]
        
        while self.running:
            try:
                # 1. Construct dynamic mock rate data
                hotel = random.choice(sample_hotels)
                room = random.choice(sample_rooms)
                price = round(random.uniform(50.0, 350.0), 2)
                # Introduce duplicate rates (same hotel, date, room)
                # We fix the date to "2026-05-22" or "2026-05-23" to trigger deduplication
                date_str = random.choice(["2026-05-22", "2026-05-23"])
                
                # Randomly inject dirty data (approx 10% rate)
                inject_error = random.random() < 0.10
                if inject_error:
                    error_type = random.choice(["NEGATIVE_PRICE", "EMPTY_NAME"])
                    if error_type == "NEGATIVE_PRICE":
                        price = -99.99
                    elif error_type == "EMPTY_NAME":
                        hotel = " "
                
                payload = {
                    "hotel_name": hotel,
                    "price": price,
                    "currency": "usd",
                    "date": date_str,
                    "room_type": room,
                    "inventory_count": random.randint(1, 20)
                }
                
                # Push payload to central shared Queue
                self.queue.put(payload)
                
                # Sleep between 100ms to 500ms
                time.sleep(random.uniform(0.1, 0.5))
                
            except Exception as e:
                logger.error(f"Error in producer {self.worker_name}: {e}")
                
        logger.info(f"Producer Thread '{self.worker_name}' stopped.")

    def stop(self):
        self.running = False
