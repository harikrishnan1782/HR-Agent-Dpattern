"""
ui/reimburse_tab.py

Handles the Streamlit UI layout and interactions for the Expense Reimbursement tab.
Integrates with Microsoft Graph API for SharePoint uploads and Outlook alerts.
"""

import uuid
import streamlit as st
from modules.reimbursement import (
    upload_receipt_to_sharepoint,
    track_expense_in_list,
    send_hr_alert
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit

def render_reimburse_tab():
    st.subheader("Submit Travel & Business Expenses")
    
    st.markdown("#### Employee Information")
    col1, col2 = st.columns(2)
    emp_name = col1.text_input("Employee Name *")
    emp_email = col2.text_input("Employee Email (Must be an @datapattern.ai) *")
    
    col3, col4, col5 = st.columns(3)
    team = col3.selectbox("Team *", ["Data Engineering", "Gen AI", "Sales", "HR", "Pre Sales"])
    purpose = col4.text_input("Purpose of Visit *")
    place = col5.text_input("Place of Visit *")
    
    st.markdown("#### Travel Dates")
    # Added a third column to cleanly display the calculated days
    d1, d2, d3 = st.columns([2, 2, 1])
    from_date = d1.date_input("From Date *", format="DD/MM/YYYY")
    to_date = d2.date_input("To Date *", format="DD/MM/YYYY")
    
    # --- AUTOMATIC DAYS CALCULATION ---
    # Calculate days (adding 1 so same-day trips count as 1 day)
    if to_date >= from_date:
        total_days = (to_date - from_date).days + 1
    else:
        total_days = 0
        
    # Display it cleanly in the UI
    d3.metric("Total Days", f"{total_days} Day(s)")
    
    st.markdown("#### Expense Details")
    
    # --- CUSTOM DYNAMIC UI ROWS ---
    # Initialize a list of unique row IDs in session state if it doesn't exist
    if "expense_rows" not in st.session_state:
        st.session_state.expense_rows = [str(uuid.uuid4())]

    # Column Headers
    hc1, hc2, hc3 = st.columns([5, 3, 1])
    hc1.markdown("**Expenditure**")
    hc2.markdown("**Amount (Rs.)**")
    hc3.markdown("**Action**")

    # Render each row based on the session state
    for row_id in st.session_state.expense_rows:
        c1, c2, c3 = st.columns([5, 3, 1])
        
        with c1:
            st.text_input("Expenditure", key=f"exp_{row_id}", label_visibility="collapsed", placeholder="e.g. Flight Ticket")
        with c2:
            st.number_input(
                "Amount", 
                key=f"amt_{row_id}", 
                label_visibility="collapsed", 
                min_value=0.0, 
                value=None,          # Makes the box start completely blank
                placeholder="0.00",  # Shows a grayed-out 0.00 until typed
                format="%0.2f",      # Automatically formats to 2 decimal places
                step=100.0
            )
        with c3:
            # If the delete button is clicked, remove the row ID and immediately rerun the app to update the UI
            if st.button("DELETE", key=f"del_{row_id}"):
                st.session_state.expense_rows.remove(row_id)
                st.rerun()

    # Add Row Button
    if st.button("+ Add Another Row"):
        st.session_state.expense_rows.append(str(uuid.uuid4()))
        st.rerun()

    # --- AUTOMATIC TOTAL CALCULATION ---
    # Sum up the values of all currently existing number inputs
    total_expense = 0.0
    for row_id in st.session_state.expense_rows:
        # We must pull the value and check if it's None (since blank boxes now return None instead of 0.0)
        val = st.session_state.get(f"amt_{row_id}")
        if val is not None:
            total_expense += val
            
    # Display the dynamic total
    st.markdown(f"<h3 style='color: #4acfb6; padding-top: 10px;'>Total Expense: Rs. {total_expense:,.2f}</h3>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("#### Receipt Upload")
    receipt_file = st.file_uploader("Consolidated Bills (PDF only) *", type=["pdf"])
    
    # Submission
    submitted = st.button("Submit Reimbursement", type="primary", use_container_width=True)
    
    if submitted:
        # 1. Validation
        if not emp_name or not emp_email or not team or not purpose or not receipt_file:
            st.error("Please fill in all required fields and upload the PDF receipt.")
        elif receipt_file.size > MAX_FILE_SIZE:
            st.error(f"Action Blocked: File size is {receipt_file.size / (1024*1024):.1f}MB. It exceeds the 10MB limit.")
        elif total_days <= 0:
            st.error("Invalid dates: 'To Date' cannot be before 'From Date'.")
        elif total_expense <= 0:
            st.error("Total expense must be greater than 0. Please add an amount.")
        else:
            with st.status("Processing Reimbursement via Microsoft Graph...", expanded=True) as status:
                try:
                    file_bytes = receipt_file.getvalue()
                    formatted_date = from_date.strftime("%d-%m-%Y")
                    
                    st.write("Uploading PDF to SharePoint Document Library...")
                    sharepoint_link = upload_receipt_to_sharepoint(
                        file_bytes=file_bytes, 
                        employee_name=emp_name, 
                        team=team, 
                        date_str=formatted_date
                    )
                    
                    st.write("Appending data to SharePoint HR List...")
                    track_expense_in_list(
                        employee_name=emp_name,
                        team=team,
                        purpose=purpose,
                        place=place,
                        total_days=total_days,   # <--- PASSING THE NEW VARIABLE HERE
                        total_expense=total_expense,
                        file_url=sharepoint_link
                    )
                    
                    st.write(f"Dispatching email from {emp_email} to HR...")
                    send_hr_alert(
                        employee_email=emp_email,
                        employee_name=emp_name, 
                        team=team, 
                        total_expense=total_expense, 
                        sharepoint_link=sharepoint_link
                    )
                    
                    # Clear the dynamic rows upon successful submission
                    st.session_state.expense_rows = [str(uuid.uuid4())]
                    
                    status.update(label="Reimbursement Successfully Processed!", state="complete", expanded=False)
                    st.success(f"Success! Rs. {total_expense:,.2f} tracked, PDF uploaded to SharePoint, and HR Notified.")
                    
                except Exception as e:
                    status.update(label="Pipeline Failed", state="error")
                    st.error(f"An error occurred during processing: {str(e)}")