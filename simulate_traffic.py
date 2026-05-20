import time
import requests
import random
import sys

API_URL = "http://localhost:8000/transaction"

print("Starting live traffic simulation. Make sure the FastAPI backend is running!")
print("Press Ctrl+C to stop.")

try:
    while True:
        user_id = random.randint(1, 5) # Let's stick to a few users
        
        # 85% normal, 15% fraudulent
        is_fraud = random.random() < 0.15
        
        if is_fraud:
            # Fraud: Very high amount, far away
            amount = random.uniform(2000, 8000)
            lat = random.uniform(30.0, 50.0)
            lon = random.uniform(-100.0, -80.0)
            print(f"🚨 Simulating FRAUD transaction for user {user_id}: ${amount:.2f} at ({lat:.2f}, {lon:.2f})")
        else:
            amount = random.uniform(10, 300)
            lat = random.uniform(40.0, 41.0) # Consistent base location roughly
            lon = random.uniform(-74.0, -73.0)
            print(f"✅ Simulating normal transaction for user {user_id}: ${amount:.2f}")

        data = {
            "user_id": user_id,
            "amount": amount,
            "latitude": lat,
            "longitude": lon
        }
        
        try:
            response = requests.post(API_URL, json=data)
            result = response.json()
            status = result.get('status', 'unknown')
            risk = result.get('risk_score', 0)
            print(f"   -> Result: {status.upper()} | Risk Score: {risk:.1f}")
            if status in ['block', 'otp_required']:
                print(f"   -> Reasons: {result.get('reasons')}")
        except requests.exceptions.ConnectionError:
            print("Backend not running. Please start uvicorn using: uvicorn backend.main:app --reload")
            sys.exit(1)
            
        time.sleep(random.uniform(2.0, 5.0))
except KeyboardInterrupt:
    print("\nSimulation stopped.")
