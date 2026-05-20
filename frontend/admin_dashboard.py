import streamlit as st
import requests
import pandas as pd
import plotly.express as px

API_URL = "http://localhost:8000"

def render_admin_dashboard():
    st.title("🛡️ Admin Security Dashboard")
    st.write("Real-time monitoring of fraudulent activities.")
    
    try:
        response = requests.get(f"{API_URL}/admin/alerts")
        if response.status_code == 200:
            alerts = response.json()
            if alerts:
                df = pd.DataFrame(alerts)
                
                # KPIs
                st.subheader("System Overview")
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Flagged Alerts", len(df))
                
                high_risk = len(df[df['risk_score'] >= 80])
                med_risk = len(df[(df['risk_score'] >= 50) & (df['risk_score'] < 80)])
                
                col2.metric("Blocked (Risk > 80)", high_risk, delta_color="inverse")
                col3.metric("OTP Required (Risk 50-80)", med_risk, delta_color="off")
                
                st.divider()
                
                # Layout
                col_chart, col_table = st.columns([1, 1])
                
                with col_chart:
                    st.subheader("Alerts Distribution")
                    fig = px.histogram(df, x="risk_score", nbins=10, color="risk_score", 
                                       color_continuous_scale="Reds", title="Risk Score Frequency")
                    st.plotly_chart(fig, use_container_width=True)
                
                with col_table:
                    st.subheader("Recent Alerts")
                    # Clean up reasons for display
                    df['reasons_str'] = df['reasons'].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)
                    display_df = df[['transaction_id', 'user_id', 'risk_score', 'reasons_str', 'created_at']].sort_values('created_at', ascending=False)
                    st.dataframe(display_df, use_container_width=True)
            else:
                st.success("✅ System Secure. No fraud alerts active.")
        else:
            st.error(f"Backend returned error {response.status_code}")
    except Exception as e:
        st.error(f"Cannot connect to API: {e}. Is the backend running?")
