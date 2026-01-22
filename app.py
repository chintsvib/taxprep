from fastapi import FastAPI, UploadFile, File, Form
import pdfplumber
import io
import re
from fastapi.responses import FileResponse
from draft_1040 import generate_draft_1040

app = FastAPI()

# ---------- Helper extractors ----------

def safe_int(value):
    if value and value.replace(",", "").isdigit():
        return int(value.replace(",", ""))
    return None


def extract_wages(text):
    for line in text.splitlines():
        if re.search(
            r"Total amount from Form\(s\) W-2, box 1",
            line,
            re.IGNORECASE
        ):
            # grab all numbers on the line
            numbers = re.findall(r"([\d,]+)", line)
            if numbers:
                return safe_int(numbers[-1])  # last number = wages
    return None



def extract_agi(text):
    patterns = [
        r"Adjusted gross income.*?([\d,]+)\s*$"
    ]

    for p in patterns:
        for line in text.splitlines():
            if re.search("Adjusted gross income", line, re.IGNORECASE):
                m = re.search(p, line, re.IGNORECASE)
                if m:
                    return safe_int(m.group(1))
    return None



def extract_taxable_income(text):
    patterns = [
        r"Taxable income.*?([\d,]+)\s*$"
    ]

    for p in patterns:
        for line in text.splitlines():
            if re.search("Taxable income", line, re.IGNORECASE):
                m = re.search(p, line, re.IGNORECASE)
                if m:
                    return safe_int(m.group(1))
    return None

def extract_filing_status(text):
    status_priority = [
        "Married filing jointly",
        "Married filing separately",
        "Head of household",
        "Qualifying surviving spouse",
        "Single"
    ]

    for status in status_priority:
        matches = re.findall(status, text, re.IGNORECASE)
        if matches:
            return status

    return None


def extract_standard_deduction(text):
    if re.search(r"Standard\s+Deduction", text, re.IGNORECASE):
        return True
    return False


# ---------- API ----------

@app.post("/extract")
async def extract_pdf(
    file: UploadFile = File(...),
    password: str | None = Form(None)
):
    pdf_bytes = await file.read()
    extracted_text = ""

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes), password=password) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    extracted_text += t + "\n"

    except Exception as e:
        return {
            "status": "error",
            "reason": "pdf_open_failed",
            "message": str(e)
        }

    if not extracted_text.strip():
        return {
            "status": "rejected",
            "reason": "scanned_or_image_pdf",
            "message": "PDF has no selectable text."
        }

    return {
        "status": "success",
        "extracted_fields": {
            "filing_status": extract_filing_status(extracted_text),
            "w2_wages": extract_wages(extracted_text),
            "agi": extract_agi(extracted_text),
            "taxable_income": extract_taxable_income(extracted_text),
            "standard_deduction": extract_standard_deduction(extracted_text)
        }
    }


@app.post("/generate-draft-1040")
async def generate_draft(payload: dict):
    """
    payload contains CONFIRMED values from Lovable
    """
    pdf_path = generate_draft_1040(payload)

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename="Draft_Form_1040.pdf"
    )
