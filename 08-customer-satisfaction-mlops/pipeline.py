import os
import json
import logging
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
import mlflow
import mlflow.sklearn

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configure MLflow Local Tracker
TRACKING_URI = "mlruns"
mlflow.set_tracking_uri(f"file:///{os.path.abspath(TRACKING_URI)}")
mlflow.set_experiment("Customer_Satisfaction_Analysis")

def run_ml_pipeline():
    if not os.path.exists("data/customer_feedback.csv"):
        logger.error("Dataset missing. Run data_generator.py first.")
        return
        
    df = pd.read_csv("data/customer_feedback.csv")
    
    # Pre-processing
    X = df.drop(columns=["is_satisfied"])
    y = df["is_satisfied"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Model parameters
    n_estimators = 150
    max_depth = 6
    min_samples_split = 4
    
    # Start MLflow tracking run
    with mlflow.start_run() as run:
        logger.info("MLflow tracking run active. Initializing Random Forest training...")
        
        # Train model
        clf = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=42
        )
        clf.fit(X_train, y_train)
        
        # Make predictions
        y_pred = clf.predict(X_test)
        
        # Calculate validation metrics
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        
        logger.info(f"Model trained successfully. Accuracy: {acc:.4f}, F1: {f1:.4f}")

        # Log parameters to MLflow
        mlflow.log_param("model_type", "RandomForestClassifier")
        mlflow.log_param("n_estimators", n_estimators)
        mlflow.log_param("max_depth", max_depth)
        mlflow.log_param("min_samples_split", min_samples_split)
        
        # Log metrics to MLflow
        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("f1_score", f1)
        mlflow.log_metric("precision", precision)
        mlflow.log_metric("recall", recall)
        
        # Log training dataset shape as metadata
        mlflow.log_param("train_samples_count", len(X_train))
        mlflow.log_param("test_samples_count", len(X_test))
        
        # Register and log model in MLflow registry
        mlflow.sklearn.log_model(clf, "customer_satisfaction_rf_model")
        
        run_id = run.info.run_id
        logger.info(f"MLflow Run ID: {run_id}. Experiment logged successfully to '{TRACKING_URI}' directory.")
        
        # Duplicate to local backup JSON run log for safety
        run_summary = {
            "run_id": run_id,
            "params": {
                "n_estimators": n_estimators,
                "max_depth": max_depth,
                "min_samples_split": min_samples_split
            },
            "metrics": {
                "accuracy": acc,
                "f1_score": f1,
                "precision": precision,
                "recall": recall
            }
        }
        with open("data/last_ml_run_summary.json", "w") as f:
            json.dump(run_summary, f, indent=2)

if __name__ == "__main__":
    run_ml_pipeline()
