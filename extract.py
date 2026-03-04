import sys
sys.path.insert(0, 'pypdf-main')
from pypdf import PdfReader

reader = PdfReader("WhoFi.pdf")
text = []
for i, page in enumerate(reader.pages):
    text.append(f"--- Page {i+1} ---")
    text.append(page.extract_text())

with open("whofi.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(text))
