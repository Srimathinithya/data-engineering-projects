# ETL Pipeline Monitoring & Alerting System

Engineered a lightweight pipeline observability layer for existing ETL workflows. Added structured execution time logging, pre/post-load row count validation, schema drift detection, and automated email/Zoom alerts on pipeline failure or data quality violations. Maintained a QA dashboard tracking pipeline health across all jobs.

## Impact
* **Reliability:** Reduced undetected pipeline failures and silent row-losses to zero.
* **Resolution speed:** Drastically reduced mean time to resolution (MTTR) for data schema issues.
* **Audit Trail:** Maintained full execution time logs and metrics for scheduled ETL runs.

## Technologies
Python, PostgreSQL, SQL, SMTP, Logging Module, Pandas, Cron, Git, Docker, Slack/Zoom Webhooks

---

## Observability Architecture

This project implements three key validation mechanisms:

```mermaid
graph TD
    A[Raw Source Data] -->|Measure execution time| B(ETL Job)
    B -->|Check 1| C{Schema Drift?}
    C -->|Yes| D[Slack/Zoom & Email Alert]
    B -->|Check 2| E{Null Values?}
    E -->|Yes| F[DB Validation Alert]
    B -->|Check 3| G{Row Loss > 5%?}
    G -->|Yes| H[High Data Loss Alert]
    G -->|No| I[(Load Target Storage)]
```

### 1. Schema Drift Detector
Verifies that all columns exist and data types correspond to the expected schema. Flags unexpected new columns or missing fields without hard-crashing, allowing warning notification dispatches while keeping the pipeline active.

### 2. Volumetric Row Loss Checker
Computes row count discrepancies between source and target datasets. If transformation processes drop record counts below the safety threshold (e.g. 5%), an immediate alert is generated to prevent silent data truncation bugs.

### 3. Execution Timers
Uses a Python decorator `@monitor_execution_time` to track execution durations of independent stages, storing performance runtimes for profiling.

---

## Getting Started

### 1. Installation
Install the necessary package requirements:
```bash
pip install -r requirements.txt
```

### 2. Execute Scenario Scenarios
Run the pipeline script to witness the 3 scenarios:
```bash
python demo_pipeline.py
```

* **Scenario 1 (Normal):** Shows a smooth execution log showing step runtimes and data success metrics.
* **Scenario 2 (Schema Drift):** Catches missing columns (`room_type`) and unexpected additions, logging critical alerts and dispatching webhook payloads.
* **Scenario 3 (Row Loss):** Identifies where a filtering bug resulted in a 40% row count deletion, logging data-loss alerts to stakeholders.
