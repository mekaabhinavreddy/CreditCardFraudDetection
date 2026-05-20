import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

NUM_USERS = 100
NUM_TRANSACTIONS = 10000

def generate_data():
    data = []
    start_date = datetime.now() - timedelta(days=30)
    
    # Base locations for users (e.g., US cities)
    user_locations = {
        user_id: (np.random.uniform(25.0, 48.0), np.random.uniform(-124.0, -70.0))
        for user_id in range(1, NUM_USERS + 1)
    }
    
    for _ in range(NUM_TRANSACTIONS):
        user_id = np.random.randint(1, NUM_USERS + 1)
        base_lat, base_lon = user_locations[user_id]
        
        # 95% legitimate, 5% fraudulent
        is_fraud = 1 if random.random() < 0.05 else 0
        
        if is_fraud:
            # Fraudulent transactions: Very high amounts, or far away from base location
            amount = np.random.uniform(500, 5000)
            lat = base_lat + np.random.uniform(-10, 10) # distant
            lon = base_lon + np.random.uniform(-10, 10)
            time_offset = timedelta(days=np.random.randint(0, 30), hours=np.random.randint(0, 4)) # often late night
        else:
            # Legitimate transactions: Normal amounts, close to home
            amount = np.random.uniform(5, 300)
            lat = base_lat + np.random.uniform(-0.1, 0.1) # close
            lon = base_lon + np.random.uniform(-0.1, 0.1)
            time_offset = timedelta(days=np.random.randint(0, 30), hours=np.random.randint(7, 23)) # normal hours
            
        timestamp = start_date + time_offset
        
        data.append({
            'user_id': user_id,
            'amount': amount,
            'latitude': lat,
            'longitude': lon,
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'is_fraud': is_fraud
        })
        
    df = pd.DataFrame(data)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'synthetic_transactions.csv')
    df.to_csv(csv_path, index=False)
    print(f"Generated {NUM_TRANSACTIONS} synthetic transactions and saved to {csv_path}")

if __name__ == "__main__":
    generate_data()
