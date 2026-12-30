# Document Validation System

An AI-powered document validation web application built with **Streamlit**, **EasyOCR**, **PyMuPDF**, **pypdf**, and **SQLite**. It extracts key fields (PAN, Name, and Date of Birth) from uploaded documents and verifies them against database records with a field-by-field comparison and match score.

## Features

- **Streamlit Web Interface**: Clean workspace supporting `PAN Card`, `Aadhaar Card`, `Bank Statement`, and `KYC Form` selection.
- **Multi-Format Document Support**: Upload `PNG`, `JPG`, `JPEG`, or `PDF` files.
- **OCR & PDF Extraction**:
  - Text-based PDFs are parsed directly using `pypdf`.
  - Scanned PDFs (first 2 pages) are rasterized using `PyMuPDF` (`fitz`) and processed with `EasyOCR`.
  - Images are processed directly using `EasyOCR`.
- **Automated Field Validation**: Normalizes and compares extracted `PAN`, `Name`, and `DOB` against records stored in SQLite, returning:
  - `PASS` (3/3 fields match)
  - `REVIEW REQUIRED` (1–2/3 fields match)
  - `FAILED` (0/3 fields match)
- **Match Score & Summary Report**: Displays a structured comparison table, raw JSON views of extracted vs. database data, and a final percentage score.
- **Auto-Initialized Sample Database**: On first run, `database.py` creates `customers.db` with sample customer records so you can test right away.

## Project Structure

```text
.
├── app.py              # Streamlit UI and validation workflow
├── database.py         # SQLite setup and customer lookup
├── ocr.py              # PDF/image text extraction and regex field parsing
├── validator.py        # Normalization and field-by-field comparison logic
├── summary.py          # Match score and final report generator
├── requirements.txt    # Python dependencies
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.10+ (3.12 recommended)

### Installation

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Run the App

```bash
streamlit run app.py
```

The application will automatically initialize `customers.db` with the following sample records from `database.py`:

| PAN | Name | DOB |
| --- | --- | --- |
| `ABCDE1234F` | Rahul Sharma | `14/05/2002` |
| `FGHIJ5678K` | Priya Verma | `09/11/1998` |
| `LMNOP9012Q` | Arjun Mehta | `22/01/1995` |
| `RSTUV3456W` | Ananya Iyer | `30/07/2000` |
