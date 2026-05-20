import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AlertService")

# Simple mock for OTPs
OTP_STORE = {}

def send_alert(user_id, email, risk_score, reasons):
    """
    Mock sending an alert via Email/SMS.
    """
    message = f"🚨 FRAUD ALERT 🚨\nUser {user_id} triggered an alert. Risk Score: {risk_score:.2f}. Reasons: {reasons}"
    logger.warning(message)
    # In a real app, integrate Twilio/SendGrid here

def generate_otp(transaction_id):
    """
    Generate a 6-digit OTP for a suspicious transaction.
    """
    otp = str(random.randint(100000, 999999))
    OTP_STORE[transaction_id] = otp
    logger.info(f"Generated OTP {otp} for transaction {transaction_id}. Sending SMS...")
    return otp

def verify_otp(transaction_id, otp_input):
    """
    Verify the provided OTP.
    """
    expected = OTP_STORE.get(transaction_id)
    if expected and expected == str(otp_input):
        del OTP_STORE[transaction_id]
        return True
    return False
