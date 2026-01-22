import os
import io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

# ---------------- CONFIG ----------------

TEMPLATE_PATH = "templates/f1040_2025.pdf"   # PRINT-ONLY IRS PDF
OUTPUT_DIR = "output"
FINAL_OUTPUT = os.path.join(OUTPUT_DIR, "Draft_Form_1040.pdf")

# ---------------------------------------


def generate_draft_1040(data: dict) -> str:
    """
    Generates a static Draft IRS Form 1040 PDF by overlaying values
    at calibrated coordinates.
    """

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    reader = PdfReader(TEMPLATE_PATH)
    writer = PdfWriter()

    for i, page in enumerate(reader.pages):

        # Page 1 (index 0) → Wages
        if i == 0:
            overlay = draw_page_1(
                page.mediabox.width,
                page.mediabox.height,
                data
            )
            page.merge_page(overlay)

        # Page 2 (index 1) → Taxable income & withholding
        elif i == 1:
            overlay = draw_page_2(
                page.mediabox.width,
                page.mediabox.height,
                data
            )
            page.merge_page(overlay)

        writer.add_page(page)

    with open(FINAL_OUTPUT, "wb") as f:
        writer.write(f)

    return FINAL_OUTPUT


# ---------------- PAGE 1 ----------------

def draw_page_1(width, height, data):
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(width, height))

    # Values style
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColorRGB(0, 0, 0)

    # Line 1 – Wages, salaries, tips
    c.drawRightString(550, 330, fmt(data.get("w2_wages")))

    draw_watermark(c, width, height)

    c.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]


# ---------------- PAGE 2 ----------------

def draw_page_2(width, height, data):
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(width, height))

    # Values style
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColorRGB(0, 0, 0)

    # Line 15 – Taxable income
    c.drawRightString(550, 637, fmt(data.get("taxable_income")))

    # Line 25a – Federal income tax withheld
    c.drawRightString(450, 507, fmt(data.get("federal_withheld")))

    draw_watermark(c, width, height)

    c.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]


# ---------------- WATERMARK ----------------

def draw_watermark(c, width, height):
    c.saveState()
    c.setFont("Helvetica-Bold", 40)
    c.setFillGray(0.85)
    c.translate(width / 2, height / 2)
    c.rotate(45)
    c.drawCentredString(0, 0, "DRAFT – FOR REVIEW ONLY")
    c.restoreState()


# ---------------- FORMATTER ----------------

def fmt(value):
    if value is None or value == "":
        return ""
    return f"{int(value):,}"
