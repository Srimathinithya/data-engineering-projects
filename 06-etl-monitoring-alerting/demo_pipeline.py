import sys
import logging
import pandas as pd
from monitor import monitor_execution_time, DataQualityValidator
from alerts import AlertManager

# Config logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Expected schema constraints
EXPECTED_SCHEMA = {
    "hotel": "str",
    "price": "float",
    "room_type": "str"
}
NON_NULLABLE_COLS = ["hotel", "price"]

class HospitalityIngestPipeline:
    def __init__(self):
        self.alert_manager = AlertManager()
        self.validator = DataQualityValidator()

    @monitor_execution_time("Extraction Stage")
    def extract_stage(self, data_type="normal"):
        """Extract data frames based on scenario setups."""
        if data_type == "normal":
            return pd.DataFrame([
                {"hotel": "Grand Vista", "price": 150.00, "room_type": "Standard"},
                {"hotel": "Oceanic Spa", "price": 280.00, "room_type": "Deluxe"},
                {"hotel": "Pine Cabin", "price": 95.0, "room_type": "Standard"},
                {"hotel": "Hillside Inn", "price": 120.0, "room_type": "Deluxe"},
                {"hotel": "Urban Loft", "price": 190.0, "room_type": "Suite"}
            ])
        elif data_type == "schema_drift":
            # Missing "room_type", contains unexpected "discount_code"
            return pd.DataFrame([
                {"hotel": "Grand Vista", "price": 150.00, "discount_code": "PROMO10"},
                {"hotel": "Oceanic Spa", "price": 280.00, "discount_code": "SUMMER15"}
            ])
        elif data_type == "row_loss":
            # Start with 10 records
            return pd.DataFrame([{"hotel": f"Hotel {i}", "price": 100.0 + i, "room_type": "Standard"} for i in range(10)])

    @monitor_execution_time("Transformation & Validation Stage")
    def transform_and_validate(self, df: pd.DataFrame, data_type="normal"):
        # 1. Schema Validation
        drift_errors = self.validator.check_schema_drift(df, EXPECTED_SCHEMA)
        if drift_errors:
            self.alert_manager.send_alert(
                subject="ETL Pipeline: Schema Drift Detected",
                message="\n".join(drift_errors),
                alert_level="CRITICAL"
            )
            # We don't crash, we just alert and log the drift (representative of flexible ELT)
        
        # 2. Null Checks
        null_errors = self.validator.check_null_violations(df, NON_NULLABLE_COLS)
        if null_errors:
            self.alert_manager.send_alert(
                subject="ETL Pipeline: Null Violations Detected",
                message="\n".join(null_errors),
                alert_level="ERROR"
            )

        # 3. Simulate Transformation filtering (Scenario row loss)
        if data_type == "row_loss":
            # Introduce a bug: we accidentally drop everything except prices > 107
            transformed_df = df[df["price"] > 107.0]
        else:
            transformed_df = df.copy()

        # 4. Check for Data/Row Loss
        loss_warning = self.validator.check_row_loss(len(df), len(transformed_df), threshold_pct=5.0)
        if loss_warning:
            self.alert_manager.send_alert(
                subject="ETL Pipeline: Unexpected Row Loss Discrepancy",
                message=loss_warning,
                alert_level="WARNING"
            )

        return transformed_df

    @monitor_execution_time("Loading Stage")
    def load_stage(self, df: pd.DataFrame):
        logger.info(f"Successfully loaded {len(df)} records into warehouse target storage.")

    def run_pipeline(self, scenario="normal"):
        logger.info(f"\n========================================\n"
                    f"RUNNING SCENARIO: {scenario.upper()}\n"
                    f"========================================")
        try:
            raw_data = self.extract_stage(scenario)
            clean_data = self.transform_and_validate(raw_data, scenario)
            self.load_stage(clean_data)
            logger.info(f"Scenario {scenario.upper()} finished execution.")
        except Exception as e:
            logger.critical(f"ETL Execution halted due to unhandled failure: {e}")

if __name__ == "__main__":
    pipeline = HospitalityIngestPipeline()
    
    # Run Scenario 1: Normal clean data flow
    pipeline.run_pipeline("normal")
    
    # Run Scenario 2: Schema drift detection
    pipeline.run_pipeline("schema_drift")
    
    # Run Scenario 3: Row drop/loss warnings
    pipeline.run_pipeline("row_loss")
