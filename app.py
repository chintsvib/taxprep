from fastapi import FastAPI, UploadFile, File, Form
import pdfplumber
import io
import re

app = FastAPI()

# ---------- Helper extractors ----------

def safe_int(value):
    if value and value.replace(",", "").isdigit():
        return int(value.replace(",", ""))
    return None


def extract_wages(text):
    patterns = [
        r"Wages[, ]+salaries[, ]+tips[^\d]*([\d,]+)",
        r"Line\s*1[^\d]*([\d,]+)"
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return safe_int(m.group(1))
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
    statuses = [
        "Single",
        "Married filing jointly",
        "Married filing separately",
        "Head of household",
        "Qualifying surviving spouse"
    ]
    for status in statuses:
        if re.search(status, text, re.IGNORECASE):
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
