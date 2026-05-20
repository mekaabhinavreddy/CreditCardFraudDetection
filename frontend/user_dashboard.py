import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

def render_user_dashboard():
    st.title("👤 User Dashboard")
    st.write("View your recent transactions and resolve security alerts.")
    
    user_id = st.sidebar.number_input("Enter your User ID (e.g., 1-5)", min_value=1, value=1, step=1)
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("💳 New Transaction")
    
    # Auto-detect location feature silently
    if 'lat' not in st.session_state:
        try:
            loc_res = requests.get("http://ip-api.com/json/", timeout=2).json()
            if loc_res.get('status') == 'success':
                st.session_state.lat = loc_res['lat']
                st.session_state.lon = loc_res['lon']
                st.session_state.loc_name = f"Current IP ({loc_res.get('city', 'Unknown')})"
            else:
                raise Exception("API failure")
        except:
            st.session_state.lat = 37.7749
            st.session_state.lon = -122.4194
            st.session_state.loc_name = "Current IP (San Francisco)"

    locations = {
        st.session_state.loc_name: (st.session_state.lat, st.session_state.lon),
        "New York, USA": (40.7128, -74.0060),
        "London, UK": (51.5074, -0.1278),
        "Tokyo, Japan": (35.6762, 139.6503),
        "Sydney, Australia": (-33.8688, 151.2093)
    }
    
    selected_loc = st.sidebar.selectbox("📍 Transaction Location", list(locations.keys()))
    tx_lat, tx_lon = locations[selected_loc]

    with st.sidebar.form("new_transaction"):
        amount = st.number_input("Amount ($)", min_value=1.0, value=50.0, step=10.0)
        submit = st.form_submit_button("Submit Transaction", type="primary")
        
        if submit:
            try:
                res = requests.post(f"{API_URL}/transaction", json={
                    "user_id": user_id,
                    "amount": amount,
                    "latitude": float(tx_lat),
                    "longitude": float(tx_lon)
                })
                if res.status_code == 200:
                    data = res.json()
                    if data['status'] == 'approved':
                        st.sidebar.success(f"Approved! (Score: {data.get('risk_score', 0):.1f})")
                    else:
                        st.sidebar.warning(f"Flagged: {data['status']} (Score: {data.get('risk_score', 0):.1f})")
                        
                    if data.get('reasons'):
                        for reason in data['reasons']:
                            st.sidebar.info(reason)
                else:
                    st.sidebar.error("Failed to submit transaction.")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")

    col1, col2 = st.columns([1, 2])
    
    try:
        tx_response = requests.get(f"{API_URL}/user/transactions/{user_id}")
        if tx_response.status_code == 200:
            txs = tx_response.json()
            
            with col1:
                st.subheader("Security Center")
                otp_txs = [t for t in txs if t['status'] == 'otp_required']
                
                if otp_txs:
                    for tx in otp_txs:
                        with st.container(border=True):
                            st.warning(f"⚠️ Action Required: Transaction #{tx['id']}")
                            st.write(f"Amount: **${tx['amount']:.2f}**")
                            st.write("This transaction was flagged as unusual. Please enter the OTP sent to your device.")
                            
                            otp_input = st.text_input("Enter 6-digit OTP", key=f"otp_{tx['id']}")
                            if st.button("Verify Identity", key=f"btn_{tx['id']}", type="primary"):
                                verify_resp = requests.post(f"{API_URL}/verify-otp", json={"transaction_id": tx['id'], "otp": otp_input})
                                if verify_resp.status_code == 200:
                                    st.success("OTP Verified! Transaction approved.")
                                    st.rerun()
                                else:
                                    st.error("Invalid or expired OTP.")
                else:
                    st.info("No pending security actions.")
            
            with col2:
                st.subheader("Transaction History")
                df = pd.DataFrame(txs)
                if not df.empty:
                    df = df.sort_values('timestamp', ascending=False)
                    
                    def highlight_status(val):
                        if val == 'approved' or val == 'pending':
                            return 'color: #2e7d32' # Green
                        elif val == 'block':
                            return 'color: #c62828' # Red
                        elif val == 'otp_required':
                            return 'color: #ef6c00' # Orange
                        return ''
                    
                    display_df = df[['id', 'amount', 'status', 'timestamp']].copy()
                    st.dataframe(display_df.style.map(highlight_status, subset=['status']), use_container_width=True)
                    
                    st.subheader("📍 Transaction Locations")
                    map_df = df[['latitude', 'longitude']].rename(columns={"latitude": "lat", "longitude": "lon"})
                    st.map(map_df)
                else:
                    st.write("No transactions found.")
                    st.info("👈 Use the **New Transaction** form in the sidebar to create one!")
        else:
            st.error("Could not fetch transactions.")
    except Exception as e:
        st.error(f"Cannot connect to API: {e}")
