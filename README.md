# Data Engineering & MLOps Portfolio

A collection of 10 end-to-end data engineering and machine learning projects demonstrating real-world pipeline design, SQL analytics, observability, and MLOps practices.

---

## Projects Overview

| # | Project | Category | Key Technologies |
|---|---------|----------|-----------------|
| 01 | [Cloud Data Migration & ETL Platform](./01-cloud-data-migration-etl/) | ETL / Migration | Python, Spark, PostgreSQL, MongoDB, AWS S3 |
| 02 | [Real-Time API Ingestion Pipeline](./02-realtime-api-ingestion/) | Ingestion | Python, REST APIs, MongoDB, Pandas |
| 03 | [Attendance Data Warehouse](./03-attendance-data-warehouse/) | Data Warehousing | Spark, PostgreSQL, Star Schema, SQL |
| 04 | [Competitor Price Volatility Analytics](./04-competitor-price-analytics/) | SQL Analytics | PostgreSQL, CTEs, Window Functions, Materialized Views |
| 05 | [Student Data Management Platform](./05-student-data-platform/) | API + Storage | FastAPI, MongoDB, Spark, Docker |
| 06 | [ETL Monitoring & Alerting System](./06-etl-monitoring-alerting/) | Observability | Python, Logging, Schema Drift, SMTP Alerts |
| 07 | [AIOps Predictive Maintenance](./07-aiops-predictive-maintenance/) | ML / AIOps | Scikit-learn, Isolation Forest, PostgreSQL |
| 08 | [Customer Satisfaction Prediction – MLOps](./08-customer-satisfaction-mlops/) | MLOps | MLflow, Scikit-learn, Experiment Tracking |
| 09 | [Sales Forecasting Analytics](./09-sales-forecasting-analytics/) | Forecasting | ARIMA, FastAPI, PostgreSQL, Statsmodels |
| 10 | [Advanced Real-Time Ingestion](./10-advanced-realtime-ingestion/) | Streaming | Python, Redis, Pydantic, MongoDB, Threading |

---

## Skills Demonstrated

- **Data Ingestion:** REST API pagination, schema normalization, deduplication
- **ETL Pipelines:** Batch partitioning, delta loads, upsert strategies, multi-cloud migration
- **Data Warehousing:** Star schema design, partitioned fact tables, dimension modeling
- **SQL Analytics:** CTEs, Window Functions (LAG, DENSE_RANK), Materialized Views
- **Pipeline Observability:** Schema drift detection, row-count validation, SMTP alerting
- **Machine Learning:** Isolation Forest (unsupervised), Random Forest (supervised), ARIMA time-series
- **MLOps:** MLflow experiment tracking, model registry, parameter/metric logging
- **Concurrency:** Multi-threaded queue producers/consumers, Redis cache deduplication
- **APIs & Services:** FastAPI, Docker, PostgreSQL, MongoDB, Redis, AWS S3

---

## Getting Started

Each project is a standalone module with its own `README.md`, `requirements.txt`, and `docker-compose.yml` (where applicable). Navigate into any project directory and follow its setup instructions.

```bash
cd 01-cloud-data-migration-etl/
pip install -r requirements.txt
docker-compose up -d
python migration_pipeline.py
```

