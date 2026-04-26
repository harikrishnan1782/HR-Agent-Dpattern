"""
modules/reimbursement/outlook_service.py

Handles Microsoft Graph operations for the reimbursement system:
  - Sending an HTML alert email to HR directly from the submitting employee's Outlook mailbox.
"""

import os
from core.graph_api import graph_post

def send_hr_alert(employee_email: str, employee_name: str, team: str, total_expense: float, sharepoint_link: str = "") -> dict:
    """
    Sends an HR alert email notifying them of a new expense submission.
    
    Args:
        employee_email: The email address of the employee (used as the sender).
        employee_name: Name of the employee claiming reimbursement.
        team: The employee's team/department.
        total_expense: The total amount claimed.
        sharepoint_link: The URL to the uploaded receipt in SharePoint.
        
    Returns:
        dict: A success status and message.
    """
    hr_email = os.getenv("HR_EMAIL")
    
    if not hr_email:
        raise ValueError("CRITICAL: HR_EMAIL is missing from the .env file.")

    # 1. Construct the Subject and HTML Body
    subject = f"New Expense Reimbursement: {employee_name} - {team}"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #03616e;">New Reimbursement Request</h2>
        <p>Hello HR Team,</p>
        <p>A new expense reimbursement request has been submitted and tracked.</p>
        
        <table style="border-collapse: collapse; width: 100%; max-width: 500px; margin-top: 15px;">
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Employee:</strong></td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{employee_name}</td>
            </tr>
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Team:</strong></td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{team}</td>
            </tr>
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Amount:</strong></td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;"><b>Rs. {total_expense}</b></td>
            </tr>
        </table>

        <p style="margin-top: 20px;">
            <a href="{sharepoint_link}" style="background-color: #4acfb6; color: #0b1a17; padding: 10px 15px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                View Uploaded Receipt
            </a>
        </p>
        
        <p style="margin-top: 30px; font-size: 12px; color: #666;">
            Automated Reimbursement System
        </p>
    </body>
    </html>
    """

    # 2. Build the JSON Payload for the Graph API
    payload = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": html_body
            },
            "toRecipients": [
                {"emailAddress": {"address": hr_email}}
            ]
        },
        "saveToSentItems": "true" # Set to true so the employee sees it in their "Sent" folder
    }

    # 3. Dispatch via the API Wrapper using the Employee's email
    try:
        # The employee_email is injected right into the Microsoft Graph endpoint path
        endpoint = f"users/{employee_email.strip()}/sendMail"
        graph_post(endpoint, json_data=payload)
        
        return {"success": True, "message": f"HR Alert email dispatched successfully from {employee_email}."}
        
    except Exception as e:
        raise RuntimeError(f"Failed to send HR alert email: {str(e)}")