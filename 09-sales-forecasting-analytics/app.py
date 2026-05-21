from fastapi import FastAPI, Query, HTTPException
from forecast_engine import SalesForecaster
from typing import List, Dict

app = FastAPI(
    title="Predictive Analytics Sales Forecasting API",
    description="Statistical time-series ARIMA prediction engine serving sales forecast targets",
    version="1.0.0"
)

forecaster = SalesForecaster()

@app.get("/")
def root():
    return {"status": "active", "model": "ARIMA(5,1,2)", "endpoint": "/forecast"}

@app.get("/forecast", response_model=Dict)
def get_sales_forecast(days: int = Query(default=30, ge=1, le=90)):
    """Triggers the ARIMA forecast model and returns a list of future daily sales estimates."""
    try:
        predictions = forecaster.run_forecast(steps=days)
        return {
            "forecast_days_requested": days,
            "forecast_model_applied": "ARIMA(5,1,2)",
            "predictions": predictions
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Forecasting engine errored out: {e}"
        )
