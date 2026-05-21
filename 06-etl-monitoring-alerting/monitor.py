import time
import logging
import functools
import pandas as pd

logger = logging.getLogger(__name__)

def monitor_execution_time(step_name):
    """Decorator to measure and log execution runtime of pipeline stages."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            logger.info(f"[STAGE START] Running: {step_name}...")
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                logger.info(f"[STAGE SUCCESS] Completed: {step_name} in {duration:.4f} seconds.")
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"[STAGE FAILURE] Errored: {step_name} after {duration:.4f} seconds. Details: {e}")
                raise e
        return wrapper
    return decorator

class DataQualityValidator:
    @staticmethod
    def check_schema_drift(df: pd.DataFrame, expected_schema: dict) -> list:
        """Compares DataFrame fields and types against expected layouts. Returns list of drift errors."""
        drifts = []
        df_columns = df.columns.tolist()
        
        # 1. Check for missing columns
        for expected_col, expected_type in expected_schema.items():
            if expected_col not in df_columns:
                drifts.append(f"Missing column: '{expected_col}' is expected but was not found.")
            else:
                # 2. Check for type discrepancies
                actual_type = str(df[expected_col].dtype)
                # Map pandas/numpy type strings to standard names for simplicity
                if 'int' in expected_type and 'int' not in actual_type:
                    drifts.append(f"Type mismatch: Column '{expected_col}' should be {expected_type}, got {actual_type}.")
                elif 'float' in expected_type and 'float' not in actual_type and 'int' not in actual_type:
                    drifts.append(f"Type mismatch: Column '{expected_col}' should be {expected_type}, got {actual_type}.")
                elif 'str' in expected_type and 'object' not in actual_type:
                    drifts.append(f"Type mismatch: Column '{expected_col}' should be {expected_type}, got {actual_type}.")
        
        # 3. Check for unexpected columns
        for col in df_columns:
            if col not in expected_schema:
                drifts.append(f"Schema Drift: Detected unexpected new column: '{col}'.")
                
        return drifts

    @staticmethod
    def check_row_loss(source_count: int, target_count: int, threshold_pct: float = 5.0) -> str:
        """Checks if row quantity dropped during ETL exceeds the threshold percentage."""
        if source_count == 0:
            return "Source record count is 0. Check data feed."
            
        drop_pct = ((source_count - target_count) / source_count) * 100.0
        
        if drop_pct > threshold_pct:
            return f"Data loss warning: Source rows={source_count}, Target rows={target_count}. Loss ratio={drop_pct:.2f}% (Threshold={threshold_pct}%)."
        
        return None

    @staticmethod
    def check_null_violations(df: pd.DataFrame, non_nullable_cols: list) -> list:
        """Validates that designated fields do not contain missing/null records."""
        violations = []
        for col in non_nullable_cols:
            if col in df.columns:
                null_count = df[col].isnull().sum()
                if null_count > 0:
                    violations.append(f"Null constraint violation: Column '{col}' contains {null_count} null/missing value(s).")
        return violations
