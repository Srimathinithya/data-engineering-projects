# Automated Attendance Data Warehouse

Designed an end-to-end batch data pipeline integrating attendance capture into a structured SQL data warehouse. Applied Spark-based transformations, aggregations, and partitioned storage to process daily records at scale. Built reporting views for attendance trends, absenteeism rates, and department-level analytics.

## Impact
* **Reporting Efficiency:** Eliminated manual attendance reporting tasks completely.
* **Performance Gain:** Reduced analytical report generation times from hours of spreadsheet calculations to sub-second SQL queries.
* **Insight Generation:** Enabled department-level analytics and trend identification across 1,000+ student profiles.

## Technologies
Python, Apache Spark (PySpark), Pandas, SQL, PostgreSQL, Cron, Matplotlib

---

## Warehouse Design (Star Schema)

The database follows a dimensional modeling pattern structured to optimize query performance and reporting aggregations:

```mermaid
erDiagram
    dim_student ||--o{ fact_attendance : "has entries"
    dim_course ||--o{ fact_attendance : "includes logs"
    dim_date ||--o{ fact_attendance : "scheduled on"

    dim_student {
        int student_key PK
        string name
        string email
        string department
        int enrollment_year
    }

    dim_course {
        string course_key PK
        string course_name
        int credits
        string department
    }

    dim_date {
        int date_key PK
        date date
        string day_name
        int day_of_month
        string month_name
        int quarter
        int year
        boolean is_weekend
    }

    fact_attendance {
        int fact_id PK
        int student_key FK
        string course_key FK
        int date_key FK
        string status
        timestamp check_in_time
        string device_id
    }
```

### Partitioning Strategy
The `fact_attendance` table is range-partitioned on the `date_key` column, allowing queries querying specific months or weeks to scan only the necessary data blocks (partition pruning).

---

## Getting Started

### 1. Launch the Warehouse
Launch the local PostgreSQL instance on port 5433:
```bash
docker-compose up -d
```

### 2. Initialize Database Tables
Apply the schema definition script to create the dimension tables, fact tables, partitions, and analytic views:
```bash
# Using standard postgres client (or load schema.sql inside your favorite client)
psql -h localhost -p 5433 -U dw_admin -d attendance_dw -f warehouse_schema.sql
```

### 3. Generate Source Records
Run the generator script to construct mock check-in logs and metadata CSV files:
```bash
python attendance_generator.py
```

### 4. Run the ETL Pipeline
Process raw CSV data, populate dates, and bulk insert facts into the target schema:
```bash
python batch_processor.py
```
*(If PySpark environment parameters aren't configured locally, the ETL engine automatically runs a Pandas-to-SQL loader to populate the tables).*
