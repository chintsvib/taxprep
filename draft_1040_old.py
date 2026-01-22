import os
import io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

TEMPLATE_PATH = "templates/f1040_2025.pdf"  # PRINT-ONLY
OUTPUT_DIR = "output"
FINAL_OUTPUT = os.path.join(OUTPUT_DIR, "Draft_Form_1040.pdf")


def generate_draft_1040(data: dict) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    reader = PdfReader(TEMPLATE_PATH)
    writer = PdfWriter()

    for i, page in enumerate(reader.pages):
        if i == 0:
            overlay = draw_values(
                page.mediabox.width,
                page.mediabox.height,
                data
            )
            page.merge_page(overlay)

        writer.add_page(page)


    with open(FINAL_OUTPUT, "wb") as f:
        writer.write(f)

    return FINAL_OUTPUT


def draw_values(width, height, data):
    """
    Draw values directly onto the IRS 1040 layout.
    Coordinates are calibrated once.
    """

    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(width, height))

    # ---- DRAW VALUES (COORDINATES ARE KEY) ----
    c.setFont("Helvetica", 10)

    # # DEBUG GRID (temporary)
    # c.setFont("Helvetica", 12)
    # c.setFillGray(0.7)

    # for x in range(0, int(width), 50):
    #     c.drawString(x, 5, str(x))
    #     c.line(x, 0, x, height)

    # for y in range(0, int(height), 50):
    #     c.drawString(5, y, str(y))
    #     c.line(0, y, width, y)


    # Line 1 – Wages
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColorRGB(0, 0, 0)
    c.drawRightString(550, 330, fmt(data.get("w2_wages")))

    # Line 15 – Taxable income
    c.drawRightString(550, 637, fmt(data.get("taxable_income")))

    # Line 25a – Federal withholding
    c.drawRightString(450, 507, fmt(data.get("federal_withheld")))

    # ---- WATERMARK ----
    c.setFont("Helvetica-Bold", 40)
    c.setFillGray(0.85)
    c.saveState()
    c.translate(width / 2, height / 2)
    c.rotate(45)
    c.drawCentredString(0, 0, "DRAFT – FOR REVIEW ONLY")
    c.restoreState()

    c.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]


def fmt(value):
    if value is None:
        return ""
    return f"{int(value):,}"
