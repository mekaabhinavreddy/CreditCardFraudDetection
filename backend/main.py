from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import json

from backend.database import get_db, User, Transaction, FraudAlert
from backend.auth import verify_password, get_password_hash, create_access_token, oauth2_scheme, ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY, ALGORITHM
from backend.fraud_engine import evaluate_transaction
from backend.alert_service import generate_otp, verify_otp, send_alert
from jose import JWTError, jwt
from pydantic import BaseModel

app = FastAPI(title="Fraud Detection API")

# Schemas
class TransactionCreate(BaseModel):
    user_id: int
    amount: float
    latitude: float
    longitude: float

class OTPVerify(BaseModel):
    transaction_id: int
    otp: str

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

@app.on_event("startup")
def create_initial_users():
    db = next(get_db())
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(username="admin", hashed_password=get_password_hash("admin123"), role="admin")
        db.add(admin)
    if not db.query(User).filter(User.username == "user1").first():
        user = User(username="user1", hashed_password=get_password_hash("user123"), role="user")
        db.add(user)
    db.commit()

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

@app.post("/transaction")
def process_transaction(tx_data: TransactionCreate, db: Session = Depends(get_db)):
    # Create transaction record
    new_tx = Transaction(
        user_id=tx_data.user_id,
        amount=tx_data.amount,
        latitude=tx_data.latitude,
        longitude=tx_data.longitude,
        timestamp=datetime.utcnow(),
        status="pending"
    )
    db.add(new_tx)
    db.flush() # get ID
    
    # Get last transaction for this user
    last_tx = db.query(Transaction).filter(
        Transaction.user_id == tx_data.user_id,
        Transaction.id != new_tx.id
    ).order_by(Transaction.timestamp.desc()).first()
    
    # Get recent transactions (last 1 hour) for velocity checks
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    recent_txs = db.query(Transaction).filter(
        Transaction.user_id == tx_data.user_id,
        Transaction.id != new_tx.id,
        Transaction.timestamp >= one_hour_ago
    ).all()
    
    # Evaluate
    risk_score, reasons, action = evaluate_transaction(new_tx, last_tx, recent_txs)
    
    new_tx.status = action
    
    if action in ["block", "otp_required"]:
        alert = FraudAlert(
            transaction_id=new_tx.id,
            user_id=tx_data.user_id,
            risk_score=risk_score,
            reasons=json.dumps(reasons)
        )
        db.add(alert)
        send_alert(tx_data.user_id, "user@example.com", risk_score, json.dumps(reasons))
        
        if action == "otp_required":
            otp = generate_otp(new_tx.id)
            reasons.append(f"DEMO OTP: {otp}")
            
    db.commit()
    return {"transaction_id": new_tx.id, "status": action, "risk_score": risk_score, "reasons": reasons}

@app.post("/verify-otp")
def verify_transaction_otp(otp_data: OTPVerify, db: Session = Depends(get_db)):
    if verify_otp(otp_data.transaction_id, otp_data.otp):
        tx = db.query(Transaction).filter(Transaction.id == otp_data.transaction_id).first()
        if tx:
            tx.status = "approved"
            db.commit()
            return {"message": "OTP verified, transaction approved."}
    raise HTTPException(status_code=400, detail="Invalid or expired OTP")

@app.get("/admin/alerts")
def get_alerts(db: Session = Depends(get_db)):
    # In real app, protect this with admin auth
    alerts = db.query(FraudAlert).order_by(FraudAlert.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "transaction_id": a.transaction_id,
            "user_id": a.user_id,
            "risk_score": a.risk_score,
            "reasons": json.loads(a.reasons),
            "created_at": a.created_at,
            "resolved": a.resolved
        } for a in alerts
    ]

@app.get("/user/transactions/{user_id}")
def get_user_transactions(user_id: int, db: Session = Depends(get_db)):
    txs = db.query(Transaction).filter(Transaction.user_id == user_id).order_by(Transaction.timestamp.desc()).all()
    return [
        {
            "id": t.id,
            "amount": t.amount,
            "status": t.status,
            "timestamp": t.timestamp,
            "latitude": t.latitude,
            "longitude": t.longitude
        } for t in txs
    ]
