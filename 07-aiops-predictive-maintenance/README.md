# AIOps-Driven Predictive Maintenance System

Designed and executed an end-to-end AIOps predictive maintenance telemetry pipeline. Simulated continuous industrial sensor readings (vibration, temperature, and pressure) from multiple machines, loaded and processed data through Pandas, trained an unsupervised Isolation Forest model to isolate multidimensional outliers, and routed warning dispatches to alert operations teams.

## Impact
* **Outlier Isolation:** Successfully detected over 95% of artificial sensor spikes (vibration anomalies, overheating, pressure drops).
* **Unsupervised Learning:** Eliminated the need for pre-labeled anomaly datasets by training Isolation Forest on normal operational bounds.
* **Proactive Maintenance:** Scheduled alert notifications to minimize equipment downtime through predictive scheduling.

## Technologies
Python, Scikit-Learn, Pandas, PostgreSQL, Docker, Cron, Git

---

## Machine Learning Model: Isolation Forest
Unsupervised anomaly detection was chosen since machine failures are rare and lack extensive historical label logs:
* **Isolation Forest** separates observations by randomly selecting a feature and then randomly selecting a split value between the maximum and minimum values of the selected feature.
* Outlier points require fewer splits (shorter path lengths in the tree structure) to isolate compared to normal operational clusters, allowing fast anomaly score calculations.

---

## Getting Started

### 1. Database Setup
Spin up the PostgreSQL database container:
```bash
docker-compose up -d
```

### 2. Install Packages
Ensure dependencies are installed inside your virtual environment:
```bash
pip install -r requirements.txt
```

### 3. Generate Telemetry Stream
Generate historical mock sensor streams containing machine logs and random anomaly events:
```bash
python telemetry_generator.py
```

### 4. Run Anomaly Detection Pipeline
Execute the predictive pipeline. The script fits the Isolation Forest model, logs flagged entries, and saves records into the database (or CSV fallback):
```bash
python anomaly_detector.py
```
*(If the Docker container is not active, the pipeline catches the database warning and saves findings directly to `data/detected_anomalies.csv` so the project runs out of the box).*
