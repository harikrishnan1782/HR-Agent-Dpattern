"""
app.py

Main Entry Point for the DataPattern HR-Agent-Microsoft.
Unifies the Offer Letter Generator and the Expense Reimbursement System 
into a single, robust Streamlit interface powered by Microsoft Graph API.
"""

import os
import streamlit as st
from dotenv import load_dotenv

# Import UI components
from ui.offer_tab import render_offer_tab
from ui.reimburse_tab import render_reimburse_tab

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================
load_dotenv()  # Loads Azure AD, Graph, SharePoint IDs

# ==========================================
# STREAMLIT PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="DataPattern · HR Automation Agent",
    page_icon="🏢",
    layout="wide"
)

# ==========================================
# LOAD CUSTOM CSS (Optional)
# ==========================================
CSS_PATH = os.path.join("assets", "styles.css")

if os.path.exists(CSS_PATH):
    with open(CSS_PATH, "r", encoding="utf-8") as css_file:
        st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)

# ==========================================
# MAIN PAGE HEADER
# ==========================================
st.title("DataPattern HR Automation Agent 🏢")
st.markdown(
    "One unified portal for generating offer letters and processing expense reimbursements via Microsoft 365."
)
st.markdown("---")

# ==========================================
# APPLICATION TABS
# ==========================================
tab_offer, tab_reimburse = st.tabs(["📝 Offer Letter Generator", "💸 Expense Reimbursement"])

with tab_offer:
    render_offer_tab()

with tab_reimburse:
    render_reimburse_tab()