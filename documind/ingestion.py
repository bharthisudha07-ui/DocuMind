"""Document upload + text extraction (PDF via PyMuPDF, DOCX via python-docx)."""
from pathlib import Path
import fitz  # PyMuPDF
from docx import Document


def extract_pdf(path):
    pages = []
    with fitz.open(path) as doc:
        for i, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                pages.append({"page": i, "text": text})
    return pages


def extract_docx(path, paras_per_page=40):
    """Word files have no fixed pages, so we group paragraphs into
    pseudo-pages (approximation) to keep citations consistent."""
    doc = Document(path)
    paras = [p.text for p in doc.paragraphs if p.text.strip()]
    pages = []
    for i in range(0, len(paras), paras_per_page):
        pages.append({"page": i // paras_per_page + 1,
                      "text": "\n".join(paras[i:i + paras_per_page])})
    return pages


def extract_text(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        pages = extract_pdf(str(path))
    elif ext == ".docx":
        pages = extract_docx(str(path))
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    return [{"source": path.name, **p} for p in pages]
