# Cloud Data Migration & ETL Optimization Platform

Designed and executed a multi-stage ETL platform to migrate 500+ GB of hospitality market data (StorTrack, FareTrack, LAR) across AWS S3, Wasabi, PostgreSQL, and MongoDB. Built Python-based migration scripts with batch partitioning, schema validation, and delta load strategies to ensure zero data loss and consistent refresh cycles.

## Impact
* **Zero Data Loss:** Ensured absolute data integrity during migration across multi-cloud infrastructure.
* **Optimized Execution Time:** Reduced processing latency through batch partitioning and chunked uploads.
* **Automation:** Eliminated manual refresh cycles via automated, schedule-ready workflows.

## Technologies
Python, Apache Spark (PySpark), Pandas, PyMongo, PostgreSQL, MongoDB, AWS S3, Wasabi, Docker, Cron, SQL

---

## Architecture Diagram
```mermaid
graph TD
    A[S3/Wasabi Bucket: raw-data] -->|Boto3 / PySpark Extract| B(ETL Migration Engine)
    B -->|Schema Validation| C{Valid Schema?}
    C -->|No| D[Log Validation Error & Alert]
    C -->|Yes| E[Batch Partitioning]
    E -->|ON CONFLICT Upsert| F[(PostgreSQL Warehouse)]
    E -->|Bulk Upsert| G[(MongoDB Cache/API Layer)]
```

## Getting Started

### 1. Prerequisites
- Docker & Docker Compose
- Python 3.8+

### 2. Infrastructure Setup
Spin up local instances of PostgreSQL, MongoDB, and MinIO (mock S3):
```bash
docker-compose up -d
```

### 3. Local Installation
Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Running the Pipeline
Simply execute the main pipeline script. The script automatically runs a bootstrap phase to create local MinIO buckets, uploads mock CSV rates data, and triggers the ETL process.
```bash
python migration_pipeline.py
```

## Technical Decisions
1. **Delta Loading (Upserts):** Used `ON CONFLICT DO UPDATE` in Postgres and `.update_one(..., upsert=True)` in MongoDB to make the pipeline fully idempotent, preventing record duplication on rerun.
2. **Hybrid Storage Layer:** PostgreSQL acts as the historical star-schema data warehouse, while MongoDB acts as the fast document store for downstream application layers.
3. **Chunked Processing:** Processed data in configurable batch partitions to bound memory utilization, allowing execution on containerized environments with limited resources.
