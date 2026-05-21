import os
import csv
import random
from datetime import datetime, timedelta

def generate_telemetry_logs():
    os.makedirs("data", exist_ok=True)
    
    # Simulate machine metadata
    machines = ["MACH-A", "MACH-B", "MACH-C"]
    start_time = datetime(2026, 5, 20, 8, 0, 0)
    
    records = []
    
    # Generate 500 rows of continuous records (1-minute intervals)
    for i in range(500):
        current_time = start_time + timedelta(minutes=i)
        
        for mach in machines:
            # Baseline normal behavior
            # MACH-A runs hot; MACH-B has higher baseline vibration
            if mach == "MACH-A":
                temp = random.normalvariate(75.0, 3.0)
                vibe = random.normalvariate(2.1, 0.2)
                pressure = random.normalvariate(45.0, 2.0)
            elif mach == "MACH-B":
                temp = random.normalvariate(68.0, 2.0)
                vibe = random.normalvariate(4.0, 0.4)
                pressure = random.normalvariate(50.0, 3.0)
            else: # MACH-C
                temp = random.normalvariate(70.0, 2.5)
                vibe = random.normalvariate(2.5, 0.3)
                pressure = random.normalvariate(48.0, 2.5)
                
            # Random anomaly injection (approx 3% probability)
            is_anomaly = random.random() < 0.03
            anomaly_type = "NONE"
            
            if is_anomaly:
                trigger = random.choice(["TEMP_SPIKE", "VIBE_SPIKE", "PRESSURE_DROP"])
                if trigger == "TEMP_SPIKE":
                    temp += random.uniform(25.0, 45.0)
                    anomaly_type = "TEMP_SPIKE"
                elif trigger == "VIBE_SPIKE":
                    vibe += random.uniform(5.0, 8.0)
                    anomaly_type = "VIBE_SPIKE"
                elif trigger == "PRESSURE_DROP":
                    pressure -= random.uniform(20.0, 35.0)
                    anomaly_type = "PRESSURE_DROP"
            
            records.append({
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "machine_id": mach,
                "temperature": round(temp, 2),
                "vibration": round(vibe, 2),
                "pressure": round(pressure, 2),
                "injected_anomaly": anomaly_type
            })

    with open("data/raw_telemetry.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "machine_id", "temperature", "vibration", "pressure", "injected_anomaly"])
        writer.writeheader()
        writer.writerows(records)
        
    print(f"Generated {len(records)} raw telemetry rows inside 'data/raw_telemetry.csv'.")

if __name__ == "__main__":
    generate_telemetry_logs()
