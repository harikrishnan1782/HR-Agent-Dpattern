import os
import time
from datetime import datetime
from core.graph_api import graph_put, graph_post

def upload_receipt_to_sharepoint(file_bytes: bytes, employee_name: str, team: str, date_str: str) -> str:
    site_id = os.getenv("SHAREPOINT_SITE_ID")
    if not site_id:
        raise ValueError("CRITICAL: SHAREPOINT_SITE_ID is missing from the .env file.")

    # FIX: Updated to match your new DD-MM-YYYY format from the UI
    try:
        date_obj = datetime.strptime(date_str, "%d-%m-%Y")
    except ValueError:
        # Fallback in case the old format is sent
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")

    year = str(date_obj.year)
    month = date_obj.strftime("%B")
    
    safe_emp_name = employee_name.replace(' ', '_')
    timestamp = int(time.time())
    file_name = f"{safe_emp_name}_Receipt_{timestamp}.pdf"
    
    # Path: Reimbursements/Data Engineering/2026/April/Arjun_Receipt_12345.pdf
    folder_path = f"Reimbursements/{team}/{year}/{month}/{file_name}"
    endpoint = f"sites/{site_id}/drive/root:/{folder_path}:/content"
    
    try:
        response = graph_put(endpoint, data=file_bytes, content_type="application/pdf")
        # Use the absolute webUrl for the tracker and email
        return response.get("webUrl", "")
    except Exception as e:
        raise RuntimeError(f"SharePoint File Upload Failed: {str(e)}")


# FIX: Added 'total_days: int' to the function signature right before total_expense
def track_expense_in_list(employee_name: str, team: str, purpose: str, place: str, total_days: int, total_expense: float, file_url: str) -> dict:
    site_id = os.getenv("SHAREPOINT_SITE_ID")
    list_id = os.getenv("SHAREPOINT_LIST_ID")
    
    if not site_id or not list_id:
        raise ValueError("CRITICAL: IDs missing from .env")

    # If 'ReceiptLink' is a Hyperlink column in SharePoint, use this format.
    # If it is just a Text column, you can keep it as: "ReceiptLink": file_url
    payload = {
        "fields": {
            "Title": employee_name,
            "Team": team,
            "Purpose": purpose,
            "Place": place,
            "TotalDays": int(total_days),          # Now this variable exists!
            "TotalExpense": float(total_expense),  
            "ReceiptLink": file_url                
        }
    }

    endpoint = f"sites/{site_id}/lists/{list_id}/items"
    
    try:
        response = graph_post(endpoint, json_data=payload)
        return response
    except Exception as e:
        # This is where your 404/400 errors happen if column names are wrong
        raise RuntimeError(f"SharePoint List Tracking Failed: {str(e)}")