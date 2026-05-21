import os
import random
import psycopg2
from datetime import datetime, timedelta
import pandas as pd

DB_HOST = "localhost"
DB_PORT = 5436
DB_NAME = "sales_db"
DB_USER = "sales_analyst"
DB_PASSWORD = "sales_password123"

def init_and_seed():
    os.makedirs("data", exist_ok=True)
    
    # 1. Generate 180 days of historical sales
    start_date = datetime(2025, 11, 20)
    records = []
    
    for i in range(180):
        current_date = start_date + timedelta(days=i)
        is_weekend = current_date.weekday() >= 5
        
        # Define baseline trend (slowly growing sales)
        base = 1500.00 + (i * 4.5)
        # Apply weekly seasonality (weekends have +30% sales)
        seasonality = 1.30 if is_weekend else 1.0
        # Random noise
        noise = random.uniform(-150.0, 150.0)
        
        daily_total = round((base * seasonality) + noise, 2)
        transaction_count = random.randint(45, 80) if is_weekend else random.randint(30, 55)
        
        records.append((
            current_date.date(),
            daily_total,
            transaction_count
        ))
        
    df = pd.DataFrame(records, columns=["date", "total_sales", "transaction_count"])
    df.to_csv("data/historical_sales.csv", index=False)
    print("Mock historical sales saved to 'data/historical_sales.csv'.")

    # 2. Upload to PostgreSQL
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        cursor.execute("""
            DROP TABLE IF EXISTS daily_sales;
            CREATE TABLE daily_sales (
                date DATE PRIMARY KEY,
                total_sales NUMERIC(12, 2) NOT NULL,
                transaction_count INT NOT NULL
            );
        """)
        conn.commit()
        
        insert_query = "INSERT INTO daily_sales (date, total_sales, transaction_count) VALUES (%s, %s, %s);"
        cursor.executemany(insert_query, records)
        conn.commit()
        
        print("Successfully seeded daily_sales table in PostgreSQL.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"PostgreSQL seeding skipped: {e}")
        print("Verify PostgreSQL container is active on port 5436. (Will run using local CSV fallback).")

if __name__ == "__main__":
    init_and_seed()
