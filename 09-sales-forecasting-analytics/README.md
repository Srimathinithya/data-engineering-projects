# Predictive Analytics for Sales Forecasting

Build a predictive sales forecasting model using statistical ARIMA time-series algorithms. Integrates a transactional history database, an automated model training engine, and a FastAPI deployment layer serving daily sales forecasting predictions.

## Impact
* **Inventory Optimization:** Provided revenue stakeholders with 30-day ahead demand projections.
* **Accuracy Improvement:** Leveraged weekly seasonality features to model peak weekend surges.
* **API Delivery:** Standardized access to predictive models via lightweight REST endpoints.

## Technologies
Python, FastAPI, Uvicorn, Statsmodels, Scikit-Learn, Pandas, PostgreSQL, Docker, Git

---

## Statistical Modeling: ARIMA(5,1,2)

The system deploys an **ARIMA** (Autoregressive Integrated Moving Average) model to capture complex seasonal patterns:
* **p (5) Autoregression (AR):** Uses the relationship between an observation and a number of lagged observations.
* **d (1) Integration (I):** Uses differencing of raw observations (subtracting an observation from an observation at the previous time step) to make the time series stationary.
* **q (2) Moving Average (MA):** Models the error terms as a linear combination of error terms occurring contemporaneously and at various times in the past.

---

## Getting Started

### 1. Database Setup
Spin up the PostgreSQL transactional database:
```bash
docker-compose up -d
```

### 2. Install Packages
Install dependencies within your virtual environment:
```bash
pip install -r requirements.txt
```

### 3. Initialize & Seed Database
Apply schema layouts and write 180 days of historical sales records:
```bash
python db_setup.py
```

### 4. Deploy Forecasting API
Launch the FastAPI development server:
```bash
uvicorn app:app --reload --port 8000
```

Access the interactive API documentation at [http://localhost:8000/docs](http://localhost:8000/docs) and make a query to `/forecast?days=30` to check the predictions payload.
