# Competitor Benchmarking & Price Volatility Analytics Pipeline

Developed an analytics pipeline using advanced SQL techniques — CTEs, window functions, and partitioned queries — to generate competitor pricing benchmarks, inventory trend reports, and price volatility scorecards from raw hospitality market data. Automated weekly report generation with email delivery.

## Impact
* **Revenue Intelligence:** Delivered actionable pricing indexes and volatility scorecards to revenue management teams.
* **Query Performance:** Reduced query and report generation latency by standardizing complex analytical logic into indexed database views and materialized tables.
* **Automation:** Automated reports compilation and triggered simulated email delivery distributions.

## Technologies
Python, PostgreSQL, SQL (CTEs, Window Functions, Partitioning, Materialized Views), Pandas, SMTP Automation, Git

---

## Analytics Logic Explained

The pipeline implements advanced PostgreSQL analytical functions:

### 1. Daily Volatility Calculation
Using `LAG` to retrieve the previous day's price and compute percentage change:
```sql
LAG(price, 1) OVER (PARTITION BY hotel_name, room_type ORDER BY date)
```

### 2. Rolling 7-Day Price Standard Deviation
Using window framing to bound metrics to a 7-day trailing range:
```sql
STDDEV(price) OVER (
    PARTITION BY hotel_name, room_type 
    ORDER BY date 
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
)
```

### 3. Volatility Rankings
Using `DENSE_RANK` to rank competitor price volatility per day:
```sql
DENSE_RANK() OVER (
    PARTITION BY date, room_type 
    ORDER BY rolling_7d_volatility DESC
)
```

---

## Getting Started

### 1. Start the Database
Spin up the PostgreSQL server:
```bash
docker-compose up -d
```

### 2. Populate and Initialize Database
Run the seed script, which will apply `schema.sql` to construct the tables, views, and index metrics, then seed 14 days of dynamic pricing logs:
```bash
python seed_data.py
```

### 3. Run Reporting
Execute the report script to query views, output benchmarking tables to the terminal, and trigger mock email dispatches:
```bash
python reporter.py
```
