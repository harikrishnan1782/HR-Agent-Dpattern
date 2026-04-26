"""
============================================================
  email_template.py
  Builds a clean plain-text email body for offer dispatch.
  No branding, no HTML — just a professional plain email.
============================================================
"""

def build_email_html(candidate_name: str, role: str, custom_message: str = None) -> str:
    """
    Minimal clean HTML email — no colours, no dark theme,
    just a professional white-background message that looks
    native in any inbox. Includes support for UI custom messages.

    Args:
        candidate_name : Full name of the candidate.
        role           : Job title / designation.
        custom_message : Optional custom welcome message from the UI.

    Returns:
        str : Clean HTML email string.
    """
    
    # If a custom message comes from Streamlit, format it for HTML
    if custom_message and custom_message.strip():
        # Replace python newlines with HTML line breaks
        body_content = custom_message.replace('\n', '<br>')
    else:
        # The standard default DataPattern message
        body_content = (
            f"We are pleased to offer you the position of <strong>{role}</strong> "
            f"at <strong>DataPattern</strong>.<br><br>"
            f"Please find your official Offer Letter attached to this email. "
            f"Kindly review it carefully and revert with your acceptance at the earliest."
        )

    return f"""\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Offer Letter — DataPattern</title>
</head>
<body style="margin:0;padding:0;background:#ffffff;
             font-family:Arial,Helvetica,sans-serif;
             font-size:14px;color:#1a1a1a;line-height:1.7;">

  <table width="100%" cellpadding="0" cellspacing="0"
         style="background:#ffffff;padding:40px 24px;">
    <tr><td align="left" style="max-width:600px;">

      <p>Dear {candidate_name},</p>

      <p>{body_content}</p>

      <p>Should you have any questions regarding the offer or the onboarding process,
      feel free to reach out to the HR team.</p>

      <p>We look forward to welcoming you to the DataPattern family.</p>

      <p style="margin-top:32px;">
        Warm regards,<br>
        <strong>HR Team</strong><br>
        DataPattern
      </p>

    </td></tr>
  </table>

</body>
</html>"""


def build_email_plain(candidate_name: str, role: str, custom_message: str = None) -> str:
    """
    Plain-text version of the offer email.

    Args:
        candidate_name : Full candidate name.
        role           : Offered job title.
        custom_message : Optional custom welcome message.

    Returns:
        str : Plain-text email body.
    """
    
    if custom_message and custom_message.strip():
        body_content = custom_message
    else:
        body_content = (
            f"We are pleased to offer you the position of {role} at DataPattern.\n"
            f"Please find your official Offer Letter attached to this email.\n"
            f"Kindly review it carefully and revert with your acceptance at the earliest."
        )

    return (
        f"Dear {candidate_name},\n\n"
        f"{body_content}\n\n"
        f"Should you have any questions regarding the offer or the onboarding process,\n"
        f"feel free to reach out to the HR team.\n\n"
        f"We look forward to welcoming you to the DataPattern family.\n\n"
        f"Warm regards,\n"
        f"HR Team\n"
        f"DataPattern"
    )