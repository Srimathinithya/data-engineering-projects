import os
import sys
import logging
import pandas as pd
from sklearn.ensemble import IsolationForest
import psycopg2

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_HOST = "localhost"
DB_PORT = 5435
DB_NAME = "telemetry_db"
DB_USER = "telemetry_user"
DB_PASSWORD = "telemetry_password123"

def init_postgres():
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
            CREATE TABLE IF NOT EXISTS machine_anomalies (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                machine_id VARCHAR(50) NOT NULL,
                temperature NUMERIC(8, 2),
                vibration NUMERIC(8, 2),
                pressure NUMERIC(8, 2),
                anomaly_score NUMERIC(5, 4),
                reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cursor.close()
        conn.close()
        logger.info("PostgreSQL 'machine_anomalies' table verified.")
        return True
    except Exception as e:
        logger.warning(f"PostgreSQL connection offline (Using local CSV file logging): {e}")
        return False

def detect_anomalies():
    if not os.path.exists("data/raw_telemetry.csv"):
        logger.error("Telemetry source file missing. Run telemetry_generator.py first.")
        return
        
    df = pd.read_csv("data/raw_telemetry.csv")
    logger.info(f"Loaded {len(df)} telemetry logs. Training anomaly detection model...")

    # Extract numerical features for Isolation Forest
    features = ["temperature", "vibration", "pressure"]
    X = df[features]

    # Fit Isolation Forest (contamination is the expected ratio of anomalies)
    model = IsolationForest(n_estimators=100, contamination=0.03, random_state=42)
    model.fit(X)

    # Predict anomalies (-1 for outliers, 1 for inliers)
    df["prediction"] = model.predict(X)
    df["anomaly_score"] = model.decision_function(X)

    # Filter out anomalous entries
    anomalies = df[df["prediction"] == -1].copy()
    logger.info(f"Isolation Forest completed. Flagged {len(anomalies)} anomalies in telemetry feed.")

    # Save to Postgres or CSV
    db_active = init_postgres()
    
    if db_active:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            cursor = conn.cursor()
            
            insert_query = """
                INSERT INTO machine_anomalies (timestamp, machine_id, temperature, vibration, pressure, anomaly_score)
                VALUES (%s, %s, %s, %s, %s, %s);
            """
            
            for _, row in anomalies.iterrows():
                cursor.execute(insert_query, (
                    row['timestamp'], 
                    row['machine_id'], 
                    float(row['temperature']), 
                    float(row['vibration']), 
                    float(row['pressure']), 
                    float(abs(row['anomaly_score']))
                ))
            conn.commit()
            cursor.close()
            conn.close()
            logger.info("Anomalies loaded into PostgreSQL database.")
        except Exception as e:
            logger.error(f"Error loading to PostgreSQL: {e}")
            
    # Always save a copy locally
    anomalies.to_csv("data/detected_anomalies.csv", index=False)
    logger.info("Flagged anomalies written to 'data/detected_anomalies.csv'.")

    # Display some major outliers
    print("\n=== TOP 5 MOST SEVERE ANOMALIES DETECTED ===")
    severe = anomalies.sort_values(by="anomaly_score").head(5)
    print(severe[["timestamp", "machine_id", "temperature", "vibration", "pressure", "anomaly_score"]])

if __name__ == "__main__":
    detect_anomalies()
