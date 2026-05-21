import os
import logging
import pandas as pd
import psycopg2
from statsmodels.tsa.arima.model import ARIMA
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

DB_HOST = "localhost"
DB_PORT = 5436
DB_NAME = "sales_db"
DB_USER = "sales_analyst"
DB_PASSWORD = "sales_password123"

class SalesForecaster:
    def _load_data(self):
        """Loads historical sales from PostgreSQL, falling back to local CSV."""
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            df = pd.read_sql_query("SELECT date, total_sales FROM daily_sales ORDER BY date ASC;", conn)
            conn.close()
            logger.info("Loaded training data from PostgreSQL.")
            return df
        except Exception as e:
            logger.warning(f"Database fetch failed: {e}. Loading from local CSV fallback.")
            if os.path.exists("data/historical_sales.csv"):
                df = pd.read_csv("data/historical_sales.csv")
                df = df.sort_values(by="date")
                return df
            else:
                raise FileNotFoundError("No sales dataset found to train forecaster.")

    def run_forecast(self, steps=30):
        logger.info(f"Running ARIMA model to forecast next {steps} days...")
        
        df = self._load_data()
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        
        # Resample to make sure it's daily data
        series = df['total_sales'].resample('D').sum()
        
        # Fit ARIMA model
        # order=(p, d, q) -> Autoregressive, Integrated, Moving Average orders
        try:
            model = ARIMA(series, order=(5, 1, 2))
            model_fit = model.fit()
            
            # Forecast
            forecast_output = model_fit.forecast(steps=steps)
            
            # Map predictions to date strings
            last_date = series.index[-1]
            forecast_dates = [last_date + timedelta(days=i) for i in range(1, steps + 1)]
            
            predictions = []
            for date, val in zip(forecast_dates, forecast_output):
                predictions.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "predicted_sales": round(float(val), 2)
                })
            
            return predictions
        except Exception as e:
            logger.error(f"ARIMA modeling failed: {e}. Executing trend extrapolation fallback.")
            return self._run_extrapolation_fallback(series, steps)

    def _run_extrapolation_fallback(self, series, steps):
        # Linear extrapolation fallback
        last_date = series.index[-1]
        last_val = float(series.iloc[-1])
        # Calculate last 14 days growth trend average
        recent_diff = series.iloc[-1] - series.iloc[-14]
        daily_trend = float(recent_diff / 14.0)

        predictions = []
        for i in range(1, steps + 1):
            next_date = last_date + timedelta(days=i)
            # Add simple weekly seasonal variation
            is_weekend = next_date.weekday() >= 5
            weekday_mult = 1.30 if is_weekend else 1.0
            
            predicted_val = (last_val + (daily_trend * i)) * weekday_mult
            
            predictions.append({
                "date": next_date.strftime("%Y-%m-%d"),
                "predicted_sales": round(predicted_val, 2)
            })
        return predictions

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    forecaster = SalesForecaster()
    res = forecaster.run_forecast(steps=5)
    print("Forecast output preview:")
    print(res)
