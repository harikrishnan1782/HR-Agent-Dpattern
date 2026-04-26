"""
modules/offer_letter/__init__.py

Initializes the Offer Letter module.
Exposes the core functions for generating drafts, applying manual HR edits, 
and dispatching the final document via Microsoft Graph API.
"""

from .logic import generate_draft_letter, apply_edits_to_docx
from .mailer import dispatch_offer_email

__all__ = [
    "generate_draft_letter", 
    "apply_edits_to_docx", 
    "dispatch_offer_email"
]