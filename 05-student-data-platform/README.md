# Student Information & Data Management Platform

Built a scalable student data platform with a FastAPI backend, MongoDB storage, and Spark-based ETL for bulk data ingestion and transformation. Implemented schema validation, indexing strategies, and CRUD APIs supporting high-volume concurrent reads for administrative dashboards.

## Impact
* **Latency Reduction:** Optimized query response times through index tuning on target lookup fields (`student_id`, `department`, `email`).
* **Operational Efficiency:** Substituted manual single CSV administrative logs with automated bulk validation pipelines.
* **Modern Integration:** Delivered a clean, RESTful API layer consumed by administrative interfaces.

## Technologies
Python, MongoDB, Apache Spark, FastAPI, PyMongo, SQL, Docker, Git, Postman

---

## API Endpoints List

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root verification endpoint |
| `POST` | `/students` | Register a new student profile (Pydantic schema validated) |
| `GET` | `/students/{student_id}` | Retrieve individual student record |
| `PUT` | `/students/{student_id}` | Modify student information fields |
| `DELETE`| `/students/{student_id}` | Delete student record |
| `GET` | `/students/department/{dept}` | Fast index-driven query for students by department |

---

## Indexing Strategy (MongoDB)
To ensure sub-millisecond query performance on read-heavy administrative operations, the system sets up:
* **Unique Index** on `student_id` to prevent duplicate identities and accelerate lookups.
* **Secondary Index** on `department` to support rapid filtering.
* **Secondary Index** on `email` for student contact lookups.

---

## Getting Started

### 1. Run via Docker Compose
Build and run the application and database containers:
```bash
docker-compose up --build
```
This spins up:
- MongoDB on local port `27018`
- FastAPI Server on local port `8000`

### 2. Local Setup (Without Docker)
Create virtual environment and install packages:
```bash
pip install -r requirements.txt
```

### 3. Spin up API server locally
```bash
# Set local variables if MongoDB is running
uvicorn app.main:app --reload --port 8000
```
Interactive API docs will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 4. Run Bulk Spark Ingest
To load batch CSV student lists into the registry, execute the ingestion engine:
```bash
python spark_ingest.py
```
*(If local PySpark configuration isn't present, the system runs an optimized PyMongo bulk loader to process the file).*
