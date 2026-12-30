import re
from io import BytesIO

from PIL import Image

PAN_PATTERN = r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"
DATE_PATTERN = r"\b(?:0[1-9]|[12]\d|3[01])[/-](?:0[1-9]|1[0-2])[/-](?:19|20)\d{2}\b"


def _parse(text: str) -> dict:
    cleaned = " ".join(text.upper().split())
    pan = re.search(PAN_PATTERN, cleaned)
    dob = re.search(DATE_PATTERN, cleaned)
    name = re.search(
        r"(?:NAME|NAME OF HOLDER)[^A-Z0-9]*([A-Z][A-Z .]{2,40}?)(?=\s*(?:\n|PAN\b|DOB\b|DATE OF BIRTH\b|$))",
        text.upper(),
    )
    return {"name": name.group(1).strip() if name else "",
            "pan": pan.group(0) if pan else "",
            "dob": dob.group(0).replace("-", "/") if dob else "",
            "raw_text": text.strip()}


def _read_image(image) -> str:
    import easyocr
    import numpy as np

    reader = easyocr.Reader(["en"], gpu=False, verbose=False)
    return "\n".join(reader.readtext(np.array(image.convert("RGB")), detail=0))


def _error(message: str) -> dict:
    data = _parse("")
    data["error"] = message
    return data


def extract_document_data(uploaded_file) -> dict:
    raw = uploaded_file.getvalue()
    text = ""
    if uploaded_file.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(BytesIO(raw))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            if text.strip():
                return _parse(text)
        except Exception:
            pass
        try:
            import fitz

            pdf = fitz.open(stream=raw, filetype="pdf")
            pages = []
            for page_number in range(min(2, pdf.page_count)):
                page = pdf.load_page(page_number)
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
                pages.append(_read_image(image))
            pdf.close()
            return _parse("\n".join(pages))
        except ImportError:
            return _error("PDF OCR dependencies are missing. Run: py -3.12 -m pip install -r requirements.txt")
        except Exception:
            return _error("The scanned PDF could not be read. Ensure the document is clear and try again.")
    try:
        image = Image.open(BytesIO(raw)).convert("RGB")
        text = _read_image(image)
    except Exception:
        return _error("Image OCR dependency is missing. Run: py -3.12 -m pip install -r requirements.txt")
    return _parse(text)
