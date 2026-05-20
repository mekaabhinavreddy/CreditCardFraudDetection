import streamlit as st
import sys
import os

# Ensure the root directory is in the path to import backend if needed
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from frontend.admin_dashboard import render_admin_dashboard
from frontend.user_dashboard import render_user_dashboard

st.set_page_config(page_title="Fraud Detection System", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* Global font size increase */
    html, body, [class*="css"]  {
        font-size: 18px !important;
        font-family: 'Inter', 'Roboto', sans-serif !important;
    }
    /* Larger headers */
    h1 { font-size: 2.5rem !important; }
    h2 { font-size: 2rem !important; }
    h3 { font-size: 1.5rem !important; }
    
    /* Prettier buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🔐 Authentication")
st.sidebar.write("Simulate logging in as different roles.")
role = st.sidebar.radio("Select Role", ["Admin", "User"])

if role == "Admin":
    render_admin_dashboard()
else:
    render_user_dashboard()
