# Customer Satisfaction Prediction System – MLOps

Designed and built an end-to-end MLOps pipeline to predict customer satisfaction ratings and prevent support churn. Integrates synthetic data generation, Random Forest classification modeling (validated via Scikit-Learn), and MLflow experiment tracking. Automatically registers model parameters, evaluation metrics, and output binaries for deployment.

## Impact
* **Experiment Observability:** Established automated logging of classifier hyper-parameters and validation results (F1-score, accuracy, precision, recall).
* **Model Registry:** Logged binary models within MLflow registry structures, ensuring lineage tracking for production rollouts.
* **Reproducibility:** Eliminated manual model evaluation scorecards via central artifact management.

## Technologies
Python, MLflow, Scikit-Learn, Pandas, Git, ZenML

---

## MLOps Pipeline Flow

```mermaid
graph LR
    A[Raw CSV Feed] -->|Pipeline Run| B(Feature Ingestion)
    B -->|Train/Test Split| C(Model Training: RandomForest)
    C -->|Evaluation| D[Compute Metrics]
    D -->|mlflow.log_param| E[MLflow Registry]
    D -->|mlflow.log_metric| E
    C -->|mlflow.sklearn.log_model| E
```

---

## Getting Started

### 1. Install Dependencies
Initialize your virtual environment and install the package requirements:
```bash
pip install -r requirements.txt
```

### 2. Generate Training Datasets
Run the data simulator to construct customer feedback features:
```bash
python data_generator.py
```

### 3. Run Pipeline with MLflow Logging
Execute the MLOps training loop. The script automatically runs the model training, computes evaluation metrics, and registers parameters and model binaries to a local MLflow repository:
```bash
python pipeline.py
```

### 4. Start the MLflow UI Dashboard
Launch the MLflow user interface to view and compare runs:
```bash
mlflow ui
```
Once active, visit [http://localhost:5000](http://localhost:5000) in your web browser to browse the runs, parameters, metrics graphs, and registered model artifacts.
