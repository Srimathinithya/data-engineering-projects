import os
import pandas as pd
import numpy as np

def generate_customer_satisfaction_data(n_samples=800):
    os.makedirs("data", exist_ok=True)
    np.random.seed(42)
    
    # 1. Generate features
    wait_time = np.random.exponential(scale=8.0, size=n_samples) # support wait time in minutes
    first_contact = np.random.binomial(n=1, p=0.7, size=n_samples) # 1 = resolved in first contact, 0 = multiple
    resolution_time_days = np.random.exponential(scale=2.0, size=n_samples)
    sentiment_score = np.random.uniform(low=-1.0, high=1.0, size=n_samples) # text sentiment of ticket
    
    # Add noise
    noise = np.random.normal(0, 0.5, n_samples)
    
    # 2. Logic to calculate target satisfaction (is_satisfied)
    # Satisfied if wait time is low, resolved first contact, high sentiment
    satisfaction_index = (
        (10.0 - wait_time) * 0.4 +
        (first_contact * 3.0) -
        (resolution_time_days * 1.2) +
        (sentiment_score * 4.0) +
        noise
    )
    
    # Threshold for binary classification
    is_satisfied = (satisfaction_index > 0).astype(int)
    
    df = pd.DataFrame({
        "support_wait_time_mins": np.round(wait_time, 2),
        "first_contact_resolution": first_contact,
        "resolution_time_days": np.round(resolution_time_days, 2),
        "sentiment_score": np.round(sentiment_score, 2),
        "is_satisfied": is_satisfied
    })
    
    df.to_csv("data/customer_feedback.csv", index=False)
    print(f"Generated {n_samples} customer interaction profiles in 'data/customer_feedback.csv'.")

if __name__ == "__main__":
    generate_customer_satisfaction_data()
