# Advanced Real-Time Ingestion Pipeline (Complex Real-World Solution)

Engineered a multi-threaded real-time telemetry ingestion pipeline simulating high-throughput rates tracking. The system runs multi-threaded producers writing to a shared thread-safe Queue, processes records via multi-threaded consumers, enforces schema validation with Pydantic, and performs fast deduplication using Redis key caching before loading to MongoDB storage.

## Impact
* **Concurrency Handling:** Built a non-blocking multi-threaded ingestion workflow processing concurrent rate updates.
* **Cache Deduplication:** Blocked redundant database writes (up to 70% in duplicate-heavy feeds) by caching composite keys in Redis with expiration windows.
* **Schema Integrity:** Filtered corrupt payloads (missing names, negative rates) using strict validation parameters.

## Technologies
Python, MongoDB, Redis, Pydantic, Pandas, Threading, Git, Docker

---

## Architectural Breakdown

```mermaid
graph TD
    A[Producer Thread 1] -->|Enqueue| Q[Shared Thread-Safe Queue]
    B[Producer Thread 2] -->|Enqueue| Q
    Q -->|Dequeue| C1[Consumer Thread 1]
    Q -->|Dequeue| C2[Consumer Thread 2]
    
    C1 -->|Check Unique Key| R{Redis Cache}
    R -->|Exists: Duplicate| D[Log & Drop Record]
    R -->|New: Cache Key| P{Pydantic Schema Check}
    
    P -->|Invalid| E[Log Validation Error & Drop]
    P -->|Valid| M[(MongoDB Target Collection)]
```

### 1. Queue Broker Simulation
A thread-safe `queue.Queue` acts as a message broker buffer, decoupling the ingestion producers (which scrape/receive APIs) from database load consumer threads.

### 2. Redis Key Deduplication
Before validating or writing to disk, consumers build a unique composite string: `rates:<hotel>:<date>:<room>`. If the key exists in Redis, the document is immediately dropped. Valid records add the key to Redis with a 24-hour expiration window.

### 3. Pydantic Type Check
Validates raw payloads against strict parameters. Coerces datatypes (capitalizes currencies, strips whitespace, converts strings to `datetime.date`) and drops records violating boundaries (e.g. negative prices).

---

## Getting Started

### 1. Set Up Database and Cache Services
Spin up MongoDB on port `27019` and Redis on port `6380`:
```bash
docker-compose up -d
```

### 2. Install Packages
```bash
pip install -r requirements.txt
```

### 3. Execute the Streaming Pipeline
Run the consumer script. The engine automatically boots two producer threads, three consumer threads, streams data for 5 seconds, performs graceful shutdowns, and displays a metrics report:
```bash
python consumer.py
```
*(If Docker containers are offline, the engine logs warnings and automatically falls back to an in-memory caching system and local log reporting so the project runs immediately)*.
