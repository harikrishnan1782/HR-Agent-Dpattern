"""
ui/offer_tab.py
"""
import os
import streamlit as st
from modules.offer_letter import generate_draft_letter, dispatch_offer_email

# Hardcoded base template path
TEMPLATE_PATH = "modules/offer_letter/DataPattern Offer Letter_sample.docx"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB in bytes

def render_offer_tab():
    st.subheader("Offer Letter Generator & Dispatch")
    
    # --- Session State Initialization ---
    if "draft_ready" not in st.session_state:
        st.session_state.draft_ready = False
    if "email_preview" not in st.session_state:
        st.session_state.email_preview = {
            "Receiver Name": "",
            "Welcome Message": "We are thrilled to welcome you to the DataPattern team!"
        }
    if "final_bytes" not in st.session_state:
        st.session_state.final_bytes = None
    if "filename" not in st.session_state:
        st.session_state.filename = ""

    tab_details, tab_review, tab_dispatch = st.tabs([
        "1. Details & Generate", 
        "2. Email Body Preview", 
        "3. Finalize & Send"
    ])
    
    # ─── Step 1: Details & Generate ──────────────────────────────────────────
    with tab_details: 
        st.markdown("#### Candidate Information")
        c1, c2 = st.columns([1, 3])
        title = c1.selectbox("Title", ["Mr.", "Ms.", "Mrs.", "Dr."])
        cand_name = c2.text_input("Full Name *", placeholder="e.g. Arjun Sharma")
        
        c3, c4 = st.columns(2)
        role = c3.text_input("Role / Designation *", placeholder="e.g. Data Analyst")
        location = c4.text_input("Location", placeholder="e.g. Coimbatore")
        
        st.markdown("#### Dates")
        d1, d2 = st.columns(2)
        # Enforcing DD-MM-YYYY format
        offer_date = d1.date_input("Offer Date", format="DD-MM-YYYY")
        joining_date = d2.date_input("Joining Date", format="DD-MM-YYYY")
         
        if st.button("Generate Draft", type="primary"):
            if not cand_name or not role:
                st.warning("⚠️ Please fill in the Candidate Name and Role.")
            elif not os.path.exists(TEMPLATE_PATH):
                st.error(f"⚠️ Template file not found at: {TEMPLATE_PATH}")
            else:
                with st.spinner("Generating initial draft..."):
                    offer_str = offer_date.strftime("%d-%m-%Y")
                    join_str = joining_date.strftime("%d-%m-%Y")
                    
                    with open(TEMPLATE_PATH, "rb") as f:
                        template_data = f.read()
                    
                    result = generate_draft_letter(
                        template_bytes=template_data,
                        title=title, name=cand_name, role=role,
                        location=location, phone="", address="", 
                        offer_date=offer_str, joining_date=join_str,
                        hr_name="HR Team", hr_dept="Human Resources" # Hardcoded defaults so the backend doesn't crash
                    )
                    
                    if result["success"]:
                        st.session_state.draft_ready = True
                        st.session_state.filename = result["filename"]
                        st.session_state.final_bytes = result["draft_bytes"]
                        
                        # Pre-fill the email preview receiver name
                        st.session_state.email_preview["Receiver Name"] = cand_name
                        
                        # NEW: Dynamically pre-fill the exact message with the candidate's specific role
                        st.session_state.email_preview["Welcome Message"] = (
                            f"We are pleased to offer you the position of {role} at DataPattern.\n"
                            f"Please find your official Offer Letter attached to this email.\n"
                            f"Kindly review it carefully and revert with your acceptance at the earliest."
                        )
                        
                        st.success(f"✅ Draft generated for {cand_name}! Please proceed to the Email Preview tab.")
                    else:
                        st.error(f"Generation failed: {result['error']}")

    # ─── Step 2: Email Body Preview ──────────────────────────────────────────
    with tab_review:
        st.markdown("#### Customize Dispatch Email")
        st.info("Edit the email message that will be sent to the candidate. (The attached DOCX file will not be altered here).")
        
        if not st.session_state.draft_ready:
            st.warning("Please generate a draft in Step 1 first.")
        else:
            rec_name = st.text_input("Receiver Name", value=st.session_state.email_preview["Receiver Name"])
            welcome_msg = st.text_area("Welcome Message", value=st.session_state.email_preview["Welcome Message"])
            
            if st.button("Save Email Body"):
                st.session_state.email_preview["Receiver Name"] = rec_name
                st.session_state.email_preview["Welcome Message"] = welcome_msg
                st.success("Email body saved for dispatch!")
                
            st.markdown("---")
            st.markdown("##### Download Generated Draft")
            if st.session_state.final_bytes:
                st.download_button(
                    "⬇️ Download Generated DOCX", 
                    data=st.session_state.final_bytes, 
                    file_name=st.session_state.filename,
                    use_container_width=True
                )

    # ─── Step 3: Finalize & Send ─────────────────────────────────────────────
    with tab_dispatch:
        st.markdown("#### Dispatch Offer Letter")
        st.info("Upload the finalized (and signed) offer letter to attach to the email. Maximum file size: 10MB.")
        
        final_upload = st.file_uploader("Upload Final Attachment (DOCX/PDF) *", key="final_dispatch_upload")
        
        st.markdown("#### Email Routing")
        default_sender = os.getenv("SYSTEM_SENDER_EMAIL", "")
        sender_email = st.text_input("Sender Email (Authorized MS Graph Mailbox) *", placeholder="hr@datapattern.ai")
        recipient_email = st.text_input("Recipient Email *", placeholder="candidate@example.com")
        cc_email = st.text_input("CC (optional)")
        
        if st.button("🚀 Send Offer Email", type="primary"):
            if not final_upload:
                st.error("⚠️ Action Blocked: Please upload the final document.")
            elif final_upload.size > MAX_FILE_SIZE:
                st.error(f"⚠️ Action Blocked: File size is {final_upload.size / (1024*1024):.1f}MB. It exceeds the 10MB limit.")
            elif not st.session_state.draft_ready:
                st.warning("⚠️ Missing candidate context. Please complete Step 1.")
            else:
                with st.spinner("Connecting to Microsoft Graph..."):
                    attachment_bytes = final_upload.getvalue()
                    attachment_name = final_upload.name
                    
                    # Passing the customized email message parameters
                    custom_name = st.session_state.email_preview["Receiver Name"]
                    custom_message = st.session_state.email_preview["Welcome Message"]
                    
                    res = dispatch_offer_email(
                        recipient_email=recipient_email,
                        cc_email=cc_email,
                        candidate_name=custom_name,
                        role=role, # Uses the actual role from Step 1
                        docx_bytes=attachment_bytes,
                        filename=attachment_name,
                        sender_email=sender_email,
                        custom_message=custom_message 
                    )
                    
                    if res["success"]:
                        st.success(res["message"])
                        st.balloons()
                    else:
                        st.error(res["message"])