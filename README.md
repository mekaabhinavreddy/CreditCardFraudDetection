# Credit Card Fraud Detection System

This project is a comprehensive fraud detection system that uses a hybrid approach (Rule-based + Machine Learning) to detect fraudulent transactions in real-time.

## Features
- **Real-Time Monitoring**: Ingests transactions and evaluates them instantly.
- **Hybrid Fraud Engine**: Combines strict rule-based logic (amount thresholds, distance limits) with a Machine Learning model (Random Forest).
- **Location Tracking**: Detects anomalies based on transaction geolocation.
- **Dashboard**: A Streamlit frontend with dedicated User and Admin panels.
- **Alerts**: Mocked real-time notifications and OTP challenges for suspicious transactions.

## Setup Instructions

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Generate Synthetic Data and Train Model**
```bash
python ml/synthetic_data.py
python ml/train_model.py
```

3. **Start the Backend Server**
```bash
uvicorn backend.main:app --reload
```

4. **Start the Frontend Dashboard**
```bash
streamlit run frontend/app.py
```

5. **Simulate Live Traffic (Optional)**
```bash
python simulate_traffic.py
```
