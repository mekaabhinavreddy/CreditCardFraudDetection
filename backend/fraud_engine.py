import pickle
import os
import pandas as pd
from backend.location_service import detect_impossible_travel

# Load ML Model
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml', 'fraud_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml', 'scaler.pkl')

try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(SCALER_PATH, 'rb') as f:
        scaler = pickle.load(f)
    ML_AVAILABLE = True
except Exception as e:
    print(f"Warning: ML model not found at {MODEL_PATH}. Only rule-based detection will be active.")
    ML_AVAILABLE = False

def evaluate_transaction(transaction, last_tx, recent_txs=None):
    """
    Evaluate a transaction using Rule-Based Logic + ML Model.
    Returns (risk_score (0-100), reasons_list, action)
    action can be 'approve', 'otp_required', 'block'
    """
    reasons = []
    risk_score = 0.0
    
    # 1. Rule: Extremely high amount
    if transaction.amount > 5000:
        risk_score += 40
        reasons.append("Amount exceeds $5000 threshold")
    elif transaction.amount > 1000:
        risk_score += 15
        reasons.append("High amount transaction")
        
    # 1.5. Rule: Velocity Check (Amount over time)
    if recent_txs is not None:
        velocity_amount = sum(tx.amount for tx in recent_txs) + transaction.amount
        if velocity_amount > 10000:
            risk_score += 50
            reasons.append(f"High velocity: ${velocity_amount:.2f} spent in last hour")
        elif velocity_amount > 5000:
            risk_score += 25
            reasons.append(f"Elevated velocity: ${velocity_amount:.2f} spent in last hour")
            
    # 2. Rule: Impossible travel
    if last_tx:
        impossible, distance = detect_impossible_travel(
            last_tx, transaction.latitude, transaction.longitude, transaction.timestamp
        )
        if impossible:
            risk_score += 50
            reasons.append(f"Impossible travel detected (distance: {distance:.1f}km)")
            
    # 3. ML Model prediction
    if ML_AVAILABLE:
        # Prepare feature vector: ['amount', 'latitude', 'longitude', 'hour', 'day_of_week']
        dt = transaction.timestamp
        features = pd.DataFrame([{
            'amount': transaction.amount,
            'latitude': transaction.latitude,
            'longitude': transaction.longitude,
            'hour': dt.hour,
            'day_of_week': dt.weekday()
        }])
        
        scaled_features = scaler.transform(features)
        ml_prob = model.predict_proba(scaled_features)[0][1] # Probability of class 1 (fraud)
        
        # Add ML probability to risk score (up to 50 points)
        ml_score = ml_prob * 50
        risk_score += ml_score
        
        if ml_prob > 0.7:
            reasons.append(f"ML Model detected high risk ({ml_prob:.2f} probability)")
            
    # Cap risk score at 100
    risk_score = min(risk_score, 100.0)
    
    # Decision logic
    if risk_score >= 80:
        action = "block"
    elif risk_score >= 50:
        action = "otp_required"
    else:
        action = "approve"
        
    return risk_score, reasons, action
