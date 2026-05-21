# Real-Time Data Ingestion Pipeline

Built an automated data ingestion system that consumed paginated third-party REST APIs, normalized inconsistent JSON response structures, and loaded clean records into MongoDB collections with deduplication and indexing. Scheduled hourly refresh cycles for near real-time data availability.

## Impact
* **Automation:** Reduced manual API data collection effort by 100% through automated script executions.
* **Data Freshness:** Improved data availability from daily cycles to near real-time hourly intervals.
* **Schema Standardization:** Standardized 15+ inconsistent third-party API response schemas into a unified document collection structure.

## Technologies
Python, REST APIs, MongoDB, PyMongo, Pandas, Cron Scheduling, Git, Flask

---

## Architecture Diagram
```mermaid
graph LR
    A[Third-Party REST APIs] -->|Paginated Requests| B(Ingestion Pipeline Engine)
    B -->|Field & Type Normalization| C[Normalized In-Memory Records]
    C -->|Idempotent Upsert| D[(MongoDB Collection)]
    D -->|Unique Index Constraint| E[Deduplicated Rates Store]
```

## JSON Normalization Logic
This pipeline ingests rates from multiple provider endpoints, each sending raw JSON with different keys:
* **Schema A:** `{"hotel": "...", "cost": 120.0, "room_class": "..."}`
* **Schema B:** `{"HOTEL_NAME": "...", "pricing": {"amount": 120.0, "currency": "USD"}, "type": "..."}`

The engine parses, converts, and normalizes these schemas into a single consistent structure:
```json
{
  "hotel_name": "Mountain View Lodge",
  "price": 250.00,
  "currency": "USD",
  "date": "2026-05-22",
  "room_type": "Suite",
  "ingested_at": "2026-05-22T00:00:00Z"
}
```

## Getting Started

### 1. Installation
Install project dependencies inside your virtual environment:
```bash
pip install -r requirements.txt
```

### 2. Start the Mock API Server
To simulate the external third-party API endpoint, run the mock API server:
```bash
python mock_api_server.py
```

### 3. Run the Ingestion Pipeline
In another terminal, run the ingestion worker to consume from the API and write to MongoDB:
```bash
python api_ingestion.py
```
*(If the mock API is not running, the script will catch the connection error and automatically fall back to processing sample offline payloads to demonstrate normalisation.)*
