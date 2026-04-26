"""
modules/offer_letter/logic.py

Core business logic for the Offer Letter module:
  - Generates a draft and a plain-text preview for the UI.
  - Applies manual HR edits from the UI back into the DOCX XML.
"""

import os
import re
import zipfile
import tempfile

def _xml_replace(xml: str, replacements: dict) -> str:
    """Replaces placeholder tokens inside Word paragraph XML."""
    items = sorted(replacements.items(), key=lambda x: len(x[0]), reverse=True)

    def replace_para(match):
        para_xml = match.group(0)
        texts = re.findall(r'(<w:t(?:[^>]*)>)(.*?)(</w:t>)', para_xml, re.DOTALL)
        if not texts:
            return para_xml

        combined = "".join(t[1] for t in texts)

        if not any(old in combined for old, _ in items):
            return para_xml

        replaced = combined
        for old, new in items:
            replaced = replaced.replace(old, new)

        result, first = para_xml, True
        for open_tag, old_text, close_tag in texts:
            if first:
                result = result.replace(
                    open_tag + old_text + close_tag,
                    open_tag + replaced + close_tag,
                    1,
                )
                first = False
            else:
                result = result.replace(
                    open_tag + old_text + close_tag,
                    open_tag + close_tag,
                    1,
                )
        return result

    return re.sub(r"<w:p[ >].*?</w:p>", replace_para, xml, flags=re.DOTALL)

def fill_offer_letter(template_bytes: bytes, replacements: dict) -> bytes:
    """Fills a DOCX template by replacing placeholders in the Word XML."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path_in  = os.path.join(tmpdir, "template.docx")
        path_out = os.path.join(tmpdir, "filled.docx")

        with open(path_in, "wb") as f:
            f.write(template_bytes)

        with zipfile.ZipFile(path_in, "r") as zin, \
             zipfile.ZipFile(path_out, "w", zipfile.ZIP_DEFLATED) as zout:

            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    xml  = data.decode("utf-8")
                    xml  = _xml_replace(xml, replacements)
                    data = xml.encode("utf-8")
                zout.writestr(item, data)

        with open(path_out, "rb") as f:
            return f.read()

def generate_draft_letter(template_bytes: bytes, title: str, name: str, role: str, 
                          location: str, phone: str, address: str, offer_date: str, 
                          joining_date: str, hr_name: str, hr_dept: str) -> dict:
    """
    Generates the initial draft bytes and a structured dictionary 
    of the terms that will be exposed in the UI for manual editing.
    """
    full_name = f"{title} {name.strip()}"
    
    # These are the dynamic fields the HR manager can edit in the UI Text Areas
    editable_preview = {
        "Candidate Name": full_name,
        "Role / Designation": role.strip(),
        "Location": location.strip(),
        "Offer Date": offer_date.strip(),
        "Joining Date": joining_date.strip(),
        "HR Signatory": hr_name.strip()
    }

    replacements = {
        "Dear {{name}},": f"Dear {name.strip()},",
        "{{name}}": full_name,
        "{{role}}": f"</w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>{role.strip()}</w:t></w:r><w:r><w:t xml:space=\"preserve\">",
        "{{location}}": location.strip(),
        "{{phone}}": phone.strip(),
        "{{address}}": address.strip(),
        "{{date}}": offer_date.strip(),
        "{{joining_date}}": joining_date.strip(),
        "{{hr_name}}": hr_name.strip(),
        "{{hr_department}}": hr_dept.strip()
    }
    
    try:
        draft_bytes = fill_offer_letter(template_bytes, replacements)
        safe_name = name.strip().replace(" ", "_")
        filename = f"{safe_name}_Offer_Letter.docx"
        
        return {
            "success": True,
            "draft_bytes": draft_bytes,
            "filename": filename,
            "editable_preview": editable_preview,
            "raw_replacements": replacements # Cached for quick re-generation if edited
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def apply_edits_to_docx(template_bytes: bytes, base_replacements: dict, edited_preview: dict) -> bytes:
    """
    Takes the manually edited text from the UI and re-generates the final DOCX.
    """
    # Map the edited UI fields back to their respective XML placeholders
    updated_replacements = base_replacements.copy()
    
    updated_replacements["{{name}}"] = edited_preview["Candidate Name"]
    # Preserve the bold styling XML around the role
    updated_replacements["{{role}}"] = f"</w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>{edited_preview['Role / Designation']}</w:t></w:r><w:r><w:t xml:space=\"preserve\">"
    updated_replacements["{{location}}"] = edited_preview["Location"]
    updated_replacements["{{date}}"] = edited_preview["Offer Date"]
    updated_replacements["{{joining_date}}"] = edited_preview["Joining Date"]
    updated_replacements["{{hr_name}}"] = edited_preview["HR Signatory"]

    return fill_offer_letter(template_bytes, updated_replacements)