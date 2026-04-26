"""
modules/offer_letter/mailer.py

Dispatches the final edited Offer Letter using Microsoft Graph API.
"""
import os
import base64
import re
from core.graph_api import graph_post
from .email_template import build_email_html, build_email_plain

def is_valid_email(email: str) -> bool:
    """Validates the email string using regex."""
    pattern = r"^[a-zA-Z0-9_.+\-]+@[a-zA-Z0-9\-]+\.[a-zA-Z0-9\-.]+$"
    return bool(re.match(pattern, email.strip()))

def dispatch_offer_email(recipient_email: str, cc_email: str, candidate_name: str, 
                         role: str, docx_bytes: bytes, filename: str, sender_email: str,
                         custom_message: str = None) -> dict:
    
    # ---------------------------------------------------------
    # SMART FALLBACK: If the UI box is empty, pull from .env
    # ---------------------------------------------------------
    if not sender_email or not sender_email.strip():
        sender_email = os.getenv("SYSTEM_SENDER_EMAIL", "")
        
    # Now validate whatever we ended up with
    if not sender_email.strip() or not is_valid_email(sender_email.strip()):
        return {"success": False, "message": "Missing or Invalid Sender Email. Please check your .env file."}

    # Validate recipient
    if not is_valid_email(recipient_email):
        return {"success": False, "message": "Invalid recipient email address format."}

    # Format CCs
    cc_recipients = []
    if cc_email.strip():
        raw_ccs = [e.strip() for e in cc_email.replace(";", ",").split(",") if e.strip()]
        for cc in raw_ccs:
            if is_valid_email(cc):
                cc_recipients.append({"emailAddress": {"address": cc}})
            else:
                return {"success": False, "message": f"Invalid CC email format detected: {cc}"}

    # Encode the finalized document bytes to base64 for the Graph JSON payload
    b64_content = base64.b64encode(docx_bytes).decode('utf-8')

    # Construct the Microsoft Graph /sendMail JSON payload
    email_payload = {
        "message": {
            "subject": f"Offer Letter — {role} at DataPattern",
            "body": {
                "contentType": "HTML",
                # Pass the custom_message to the HTML template builder
                "content": build_email_html(candidate_name, role, custom_message=custom_message)
            },
            "toRecipients": [
                {"emailAddress": {"address": recipient_email.strip()}}
            ],
            "ccRecipients": cc_recipients,
            "attachments": [
                {
                    "@odata.type": "#microsoft.graph.fileAttachment",
                    "name": filename,
                    "contentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    "contentBytes": b64_content
                }
            ]
        },
        "saveToSentItems": "true"
    }

    try:
        # Dispatch via the Application permission endpoint
        endpoint = f"users/{sender_email.strip()}/sendMail"
        graph_post(endpoint, json_data=email_payload)
        
        return {
            "success": True,
            "message": f"Email dispatched successfully to **{recipient_email}**"
        }
    except Exception as e:
        return {"success": False, "message": f"Microsoft Graph API Error: {str(e)}"}