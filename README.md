# 🏢 DataPattern HR Automation Agent

> A unified Streamlit-powered HR automation portal for generating offer letters and processing employee expense reimbursements — fully integrated with **Microsoft 365** via the **Microsoft Graph API**.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Azure AD App Registration](#azure-ad-app-registration)
- [SharePoint Setup](#sharepoint-setup)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Using the Application](#using-the-application)
  - [Offer Letter Generator](#offer-letter-generator)
  - [Expense Reimbursement](#expense-reimbursement)
- [Environment Variables Reference](#environment-variables-reference)
- [Troubleshooting](#troubleshooting)

---

## Overview

The **DataPattern HR Automation Agent** is a two-in-one internal HR tool built with Python and Streamlit. It eliminates manual HR paperwork by automating:

1. **Offer Letter Generation** — Fill a DOCX template with candidate details, preview & edit the email body, and dispatch it via Microsoft Outlook (Graph API).
2. **Expense Reimbursement** — Employees submit their travel/business expense receipts (PDF), which are automatically uploaded to a structured SharePoint folder and logged in a SharePoint List, with an automatic email alert sent to the HR team.

Both modules are powered by the **Microsoft Graph API** using **Azure Active Directory Application (Client Credentials)** permissions — no user login required.

---

## Features

### 📝 Offer Letter Generator
- Fill in candidate details into a pre-built DOCX template
- Preview and customize the email body before dispatch
- Download the generated DOCX offer letter
- Send the finalized letter as an email attachment via Microsoft Graph
- Supports CC recipients and custom welcome messages
- Email validation for all address fields

### 💸 Expense Reimbursement
- Dynamic expense row builder (add/remove rows)
- Automatic total expense calculation
- Automatic travel days calculation from date inputs
- PDF receipt upload (max 10 MB)
- Auto-organized SharePoint folder structure: `Reimbursements/{Team}/{Year}/{Month}/`
- Expense data logged to a SharePoint List (Name, Team, Purpose, Place, Days, Amount, Receipt Link)
- Automatic HTML alert email dispatched to the HR team

---

## Architecture

```
Streamlit UI (app.py)
        │
        ├── ui/offer_tab.py          ─► modules/offer_letter/
        │                                   ├── logic.py      (DOCX template filling)
        │                                   ├── mailer.py     (Graph email dispatch)
        │                                   └── email_template.py
        │
        └── ui/reimburse_tab.py      ─► modules/reimbursement/
                                            ├── sharepoint_service.py  (Upload & List tracking)
                                            └── outlook_service.py     (HR alert email)

Both modules ──► core/
                    ├── graph_auth.py   (MSAL token acquisition via Azure AD)
                    └── graph_api.py    (Unified GET / POST / PUT wrappers for Graph API)
```

**Authentication Flow:** Azure AD Client Credentials → MSAL → Bearer Token → Microsoft Graph API v1.0

---

## Project Structure

```
HR-Agent-Microsoft/
│
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (NOT committed to Git)
├── .gitignore
│
├── assets/
│   └── styles.css                  # Custom Streamlit CSS styling
│
├── core/
│   ├── __init__.py
│   ├── graph_auth.py               # Azure AD / MSAL token handler
│   └── graph_api.py                # Graph API GET / POST / PUT wrappers
│
├── ui/
│   ├── __init__.py
│   ├── offer_tab.py                # Offer Letter tab UI & workflow
│   └── reimburse_tab.py            # Expense Reimbursement tab UI & workflow
│
└── modules/
    ├── offer_letter/
    │   ├── __init__.py
    │   ├── logic.py                # DOCX template fill & edit logic
    │   ├── mailer.py               # Graph sendMail for offer dispatch
    │   ├── email_template.py       # HTML & plain-text email builders
    │   └── DataPattern Offer Letter_sample.docx  # Base DOCX template
    │
    └── reimbursement/
        ├── __init__.py
        ├── sharepoint_service.py   # SharePoint file upload & list tracking
        └── outlook_service.py      # HR alert email via Graph
```

---

## Prerequisites

Before you begin, ensure you have the following:

| Requirement | Version / Details |
|---|---|
| **Python** | 3.9 or higher |
| **pip** | Latest version |
| **Microsoft 365 tenant** | Admin access required |
| **Azure Portal access** | To register the app |
| **SharePoint site** | With a Document Library and a custom List |

---

## Azure AD App Registration

This is the most critical setup step. The application authenticates using the **Client Credentials (app-only)** flow, meaning it acts as itself rather than impersonating a user.

### Step 1 — Register a New App

1. Go to [https://portal.azure.com](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Click **New registration**
4. Enter a name (e.g., `HR-Agent-Microsoft`)
5. Under **Supported account types**, select **Accounts in this organizational directory only**
6. Leave the **Redirect URI** blank (not needed for client credentials)
7. Click **Register**

### Step 2 — Note Your IDs

After registration, from the **Overview** page, copy and save:

- **Application (client) ID** → `AZURE_CLIENT_ID`
- **Directory (tenant) ID** → `AZURE_TENANT_ID`

### Step 3 — Create a Client Secret

1. In your app, go to **Certificates & secrets**
2. Click **New client secret**
3. Enter a description (e.g., `HR Agent Secret`) and choose an expiry
4. Click **Add**
5. **Copy the `Value` immediately** — it is only shown once → `AZURE_CLIENT_SECRET`

> ⚠️ **Warning:** Store the client secret securely. If you miss copying it, you must create a new one.

### Step 4 — Grant API Permissions

1. Go to **API permissions** → **Add a permission** → **Microsoft Graph** → **Application permissions**
2. Add the following permissions:

| Permission | Reason |
|---|---|
| `Mail.Send` | Send offer letter and HR alert emails |
| `Sites.ReadWrite.All` | Upload PDFs and write to SharePoint Lists |

3. Click **Grant admin consent for [Your Tenant]** — a Global Administrator must do this.

> ✅ After granting, each permission should show a green ✔ under the **Status** column.

---

## SharePoint Setup

The Reimbursement module requires two things in SharePoint:

### Step 1 — Create a Document Library

A standard Document Library is used to store PDF receipts. The folder structure is auto-created by the app:
```
Reimbursements/{Team}/{Year}/{Month}/{EmployeeName}_Receipt_{timestamp}.pdf
```

### Step 2 — Create a SharePoint List

Create a new SharePoint List (e.g., `Expense Tracker`) with the following **exact column names** (case-sensitive):

| Column Name | Column Type |
|---|---|
| `Title` | Single line of text (default) |
| `Team` | Single line of text |
| `Purpose` | Single line of text |
| `Place` | Single line of text |
| `TotalDays` | Number |
| `TotalExpense` | Number |
| `ReceiptLink` | Single line of text (or Hyperlink) |

### Step 3 — Get Your SharePoint Site ID and List ID

**Site ID:**
Open a browser and go to:
```
https://YOUR-TENANT.sharepoint.com/sites/YOUR-SITE/_api/site/id
```
Or use the Microsoft Graph Explorer:
```
https://graph.microsoft.com/v1.0/sites/YOUR-TENANT.sharepoint.com:/sites/YOUR-SITE
```
Copy the `id` field → `SHAREPOINT_SITE_ID`

**List ID:**
```
https://graph.microsoft.com/v1.0/sites/{site-id}/lists
```
Find your list and copy its `id` → `SHAREPOINT_LIST_ID`

---

## Installation

### Step 1 — Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:

| Package | Purpose |
|---|---|
| `streamlit>=1.35.0` | Web UI framework |
| `msal>=1.28.0` | Microsoft Authentication Library (Azure AD token) |
| `requests>=2.31.0` | HTTP calls to Microsoft Graph API |
| `python-dotenv>=1.0.0` | Load environment variables from `.env` |

---

## Configuration

### Step 1 — Create the `.env` File

Create a file named `.env` in the **root** of the project (same level as `app.py`):

```bash
# On Windows PowerShell:
New-Item -Name ".env" -ItemType "file"

# On macOS/Linux:
touch .env
```

### Step 2 — Fill in Your Credentials

Open `.env` in a text editor and add the following:

```env
# ─── Azure AD Credentials (from App Registration) ───────────────────────────
AZURE_TENANT_ID="your-tenant-id-here"
AZURE_CLIENT_ID="your-client-id-here"
AZURE_CLIENT_SECRET="your-client-secret-value-here"

# ─── SharePoint Configuration ────────────────────────────────────────────────
SHAREPOINT_SITE_ID="yourtenant.sharepoint.com,site-guid,web-guid"
SHAREPOINT_LIST_ID="your-list-guid-here"

# ─── Email Configuration ─────────────────────────────────────────────────────
# HR team email — receives expense reimbursement alert notifications
HR_EMAIL="hr@yourdomain.com"

# The authorized mailbox used to send offer letters (must have Mail.Send permission)
SYSTEM_SENDER_EMAIL="hr@yourdomain.com"
```

> ⚠️ **Security:** The `.env` file is listed in `.gitignore`. **Never commit it to version control.**

### Step 3 — Verify the DOCX Template

Ensure the offer letter template file exists at:
```
modules/offer_letter/DataPattern Offer Letter_sample.docx
```

The template must contain these placeholder tokens in its text:

| Placeholder | Replaced With |
|---|---|
| `{{name}}` | Candidate full name (e.g., `Mr. Arjun Sharma`) |
| `{{role}}` | Job designation (bolded in the DOCX) |
| `{{location}}` | Office/work location |
| `{{date}}` | Offer date (DD-MM-YYYY) |
| `{{joining_date}}` | Joining date (DD-MM-YYYY) |
| `{{hr_name}}` | HR signatory name |
| `{{hr_department}}` | HR department name |
| `Dear {{name}},` | Salutation line |

---

## Running the Application

Once configured, start the Streamlit app with:

```bash
streamlit run app.py
```

The app will be available at:
- **Local:** `http://localhost:8501`
- **Network:** `http://<your-machine-ip>:8501`

---

## Using the Application

### Offer Letter Generator

The Offer Letter module is a **3-step tabbed workflow** inside the `📝 Offer Letter Generator` tab.

#### Step 1 — Details & Generate

1. Select the candidate's **Title** (Mr. / Ms. / Mrs. / Dr.)
2. Enter the **Full Name** *(required)*
3. Enter the **Role / Designation** *(required)*
4. Enter the **Location**
5. Select the **Offer Date** and **Joining Date** using the date pickers (DD-MM-YYYY format)
6. Click **Generate Draft**

> ✅ On success, the DOCX is generated in memory and you'll see a confirmation message. Proceed to Step 2.

#### Step 2 — Email Body Preview

1. The **Receiver Name** and **Welcome Message** are pre-filled from Step 1
2. You can customize both fields freely
3. Click **Save Email Body** to lock in your changes
4. Use **⬇️ Download Generated DOCX** to download a copy of the draft for review/signing

#### Step 3 — Finalize & Send

1. **Upload the final signed document** (DOCX or PDF, max 10 MB)
2. Enter the **Sender Email** — must be an authorized Microsoft 365 mailbox with `Mail.Send` permission
3. Enter the **Recipient Email** (candidate's address)
4. Optionally add **CC** recipients (comma or semicolon separated)
5. Click **🚀 Send Offer Email**

> ✅ On success, the email with the attached offer letter is dispatched via Microsoft Graph and saved to the sender's Sent folder. 🎉

---

### Expense Reimbursement

The Expense Reimbursement module is a **single-page form** inside the `💸 Expense Reimbursement` tab.

#### Step 1 — Fill Employee Information

| Field | Description |
|---|---|
| **Employee Name** | Full name of the employee |
| **Employee Email** | Must be a valid `@datapattern.ai` Microsoft 365 mailbox |
| **Team** | Select from: Data Engineering, Gen AI, Sales, HR, Pre Sales |
| **Purpose of Visit** | Brief description of the business trip purpose |
| **Place of Visit** | City or location visited |

#### Step 2 — Enter Travel Dates

- Select **From Date** and **To Date**
- The **Total Days** are calculated automatically (inclusive of both dates)

#### Step 3 — Add Expense Rows

1. Click **+ Add Another Row** to add expense line items
2. For each row, enter the **Expenditure type** (e.g., "Flight Ticket") and the **Amount in Rs.**
3. Click **DELETE** on any row to remove it
4. The **Total Expense (Rs.)** is calculated and displayed in real time

#### Step 4 — Upload Receipt & Submit

1. Upload a **consolidated PDF receipt** (max 10 MB)
2. Click **Submit Reimbursement**

The following happens automatically upon successful submission:

| Step | Action |
|---|---|
| ☁️ **SharePoint Upload** | PDF is uploaded to `Reimbursements/{Team}/{Year}/{Month}/` |
| 📊 **SharePoint List** | A new row is added to the expense tracker list with all details |
| 📧 **HR Email Alert** | An HTML notification email is sent to the HR team with a link to the receipt |

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `AZURE_TENANT_ID` | ✅ Yes | Your Azure Active Directory Tenant ID |
| `AZURE_CLIENT_ID` | ✅ Yes | Your registered Azure App's Client (Application) ID |
| `AZURE_CLIENT_SECRET` | ✅ Yes | The client secret value generated for your Azure App |
| `SHAREPOINT_SITE_ID` | ✅ Yes | Full SharePoint Site ID (from Graph API) |
| `SHAREPOINT_LIST_ID` | ✅ Yes | ID of the SharePoint List used for expense tracking |
| `HR_EMAIL` | ✅ Yes | HR team email address that receives reimbursement alerts |
| `SYSTEM_SENDER_EMAIL` | ✅ Yes | Authorized Microsoft 365 mailbox for sending offer letters |

---

## Troubleshooting

### ❌ `CRITICAL ERROR: Missing Azure AD credentials`
- Ensure your `.env` file exists in the project root directory
- Verify `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and `AZURE_CLIENT_SECRET` are all set and correct

### ❌ `Failed to acquire MS Graph token`
- Double-check that the **Client Secret** has not expired in the Azure portal
- Verify the Tenant ID and Client ID are copied correctly (no extra spaces)

### ❌ `GRAPH POST FAILED — Status: 403 Forbidden`
- The Azure app is missing **admin consent** for the required permissions
- Go to Azure Portal → App → API Permissions → Grant admin consent

### ❌ `GRAPH POST FAILED — Status: 404` (Reimbursement)
- SharePoint List column names do not match exactly. Verify the column **internal names** in SharePoint match: `Title`, `Team`, `Purpose`, `Place`, `TotalDays`, `TotalExpense`, `ReceiptLink`

### ❌ `Template file not found`
- Ensure `modules/offer_letter/DataPattern Offer Letter_sample.docx` exists
- Do not rename or move the template file

### ❌ `Invalid recipient email address format`
- The email address entered in the UI failed regex validation
- Check for typos or extra spaces in the email field

### ❌ Email sent but employee did not receive it
- Verify the `SYSTEM_SENDER_EMAIL` or `employee_email` is a licensed Microsoft 365 mailbox
- Check the sender's **Sent Items** folder — the email should appear there

### ❌ Streamlit app crashes on start with `exit code: 1`
- Run `pip install -r requirements.txt` again to ensure all packages are installed
- Check that your Python virtual environment is activated
- Look at the terminal output for the specific error message

---

## Security Notes

- **Never commit `.env`** to version control. It is excluded by `.gitignore`.
- Rotate your **Client Secret** periodically from the Azure Portal.
- The employee email used in the Reimbursement tab must be a licensed Microsoft 365 user in your tenant (the Graph API sends mail as that user via application permissions).
- Consider restricting the Azure App's access scope using **App Role assignments** on specific sites if SharePoint permissions should be limited.


