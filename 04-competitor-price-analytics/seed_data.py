import psycopg2
from datetime import datetime, timedelta
import random

# DB connection variables
DB_HOST = "localhost"
DB_PORT = 5434
DB_NAME = "analytics_db"
DB_USER = "analyst"
DB_PASSWORD = "analytics_password123"

def seed():
    print("Connecting to Analytics Database...")
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Load schema.sql first
        print("Initializing schemas and analytical views...")
        with open("schema.sql", "r") as f:
            cursor.execute(f.read())
        conn.commit()

        # Seed data generation
        start_date = datetime(2026, 5, 8)
        hotels = [
            {"name": "Grand Palms Resort", "subject": True, "base_price": 180.00},
            {"name": "Ocean Breeze Hotel", "subject": False, "base_price": 175.00},
            {"name": "Regency Suite", "subject": False, "base_price": 210.00}
        ]
        room_types = ["Standard", "Deluxe"]

        print("Generating 14 days of rate history data...")
        records = []
        for i in range(14):
            current_date = start_date + timedelta(days=i)
            
            # Apply some weekday/weekend demand changes
            is_weekend = current_date.weekday() >= 5
            multiplier = 1.25 if is_weekend else 1.0
            
            for hotel in hotels:
                for room in room_types:
                    room_multiplier = 1.35 if room == "Deluxe" else 1.0
                    
                    # Add random price noise to simulate dynamic pricing adjustments
                    noise = random.uniform(-10.00, 15.00)
                    final_price = round((hotel["base_price"] * multiplier * room_multiplier) + noise, 2)
                    
                    inventory = random.randint(1, 15) if is_weekend else random.randint(8, 20)
                    
                    records.append((
                        hotel["name"],
                        hotel["subject"],
                        current_date.date(),
                        room,
                        final_price,
                        inventory
                    ))

        # Insert records into DB
        print(f"Inserting {len(records)} records into competitor_prices...")
        insert_query = """
            INSERT INTO competitor_prices (hotel_name, is_subject_hotel, date, room_type, price, inventory_count)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT ON CONSTRAINT unique_hotel_rate_day DO NOTHING;
        """
        cursor.executemany(insert_query, records)
        conn.commit()
        
        # Refresh Materialized View
        print("Refreshing materialized volatility views...")
        cursor.execute("REFRESH MATERIALIZED VIEW mv_price_volatility_scorecard;")
        conn.commit()
        
        print("Database seed complete.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error seeding database: {e}")
        print("Please check that PostgreSQL is running on port 5434.")

if __name__ == "__main__":
    seed()
