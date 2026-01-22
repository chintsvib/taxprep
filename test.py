from pypdf import PdfReader

reader = PdfReader("templates/f1040_2025.pdf")
fields = reader.get_fields()

for k in fields:
    print(k)
