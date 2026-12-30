from io import BytesIO

import streamlit as st
from PIL import Image

from database import init_db, fetch_customer
from ocr import extract_document_data
from summary import build_report
from validator import validate_fields

st.set_page_config(page_title="Document Validation", page_icon="📄", layout="wide")


def inject_styles():
    st.markdown("""<style>
    .stApp {background: #F4F7FC; color: #2C3E50;}
    .hero, .metric-card, .report-card {background: white; border-radius: 12px;
        padding: 1.25rem; box-shadow: 0 4px 18px rgba(44,62,80,.08);}
    .hero {background: linear-gradient(120deg, #E8E5EC, #E2F1E7); padding: 2rem;}
    .badge {display:inline-block; padding:.4rem .75rem; border-radius:999px; font-weight:700;}
    .pass {background:#E2F1E7; color:#176B3A;} .review {background:#FFF0C9; color:#9A6300;}
    .failed {background:#FCE2E2; color:#A32626;}
    div[data-testid="stFileUploader"] {background:white; border-radius:12px; padding:.5rem;}
    </style>""", unsafe_allow_html=True)


def status_badge(status: str) -> None:
    labels = {"PASS": ("pass", " PASS / Match"),
              "REVIEW REQUIRED": ("review", " REVIEW REQUIRED"),
              "FAILED": ("failed", " FAILED / Mismatch")}
    css, text = labels[status]
    st.markdown(f'<span class="badge {css}">{text}</span>', unsafe_allow_html=True)


def show_results(extracted, customer, result, report):
    st.subheader("Validation Result")
    status_badge(result["status"])
    left, right = st.columns(2)
    with left:
        st.markdown("#### Extracted OCR Data")
        st.json(extracted)
    with right:
        st.markdown("#### Database Data")
        st.json(customer)
    st.markdown("#### Field-by-field comparison")
    st.dataframe(result["comparisons"], use_container_width=True, hide_index=True)
    st.markdown("<div class='report-card'><h4>Final Report</h4>"
                f"<p>{report['summary']}</p><b>Match score: {report['score']}%</b></div>",
                unsafe_allow_html=True)


def main():
    init_db()
    inject_styles()
    st.markdown("""<div class="hero"><h1>AI-Powered Document Validation Platform</h1>
    <p>Fast, automated document verification against database records using OCR.</p></div>""",
                unsafe_allow_html=True)

    metrics = [("Total Documents Processed", "1,248"), ("Verification Accuracy", "98.4%"),
               ("Supported Types", "4")]
    cols = st.columns(3)
    for col, (label, value) in zip(cols, metrics):
        col.markdown(f"<div class='metric-card'><small>{label}</small><h2>{value}</h2></div>",
                     unsafe_allow_html=True)

    st.divider()
    st.header("Validation Workspace")
    doc_type = st.selectbox("Document type", ["PAN Card", "Aadhaar Card", "Bank Statement", "KYC Form"])
    uploaded = st.file_uploader("Upload a document", type=["png", "jpg", "jpeg", "pdf"])
    st.caption(f"Selected type: {doc_type}. For best results, ensure PAN, name, and DOB are readable.")

    if uploaded and not uploaded.name.lower().endswith(".pdf"):
        try:
            image = Image.open(BytesIO(uploaded.getvalue()))
            st.markdown("#### Image Preview")
            st.image(image, use_container_width=True)
        except Exception:
            st.warning("Preview unavailable, but the file can still be processed.")
    elif uploaded:
        st.info("PDF received. Text extraction will be attempted; image preview is not shown.")

    if st.button("Validate Document", type="primary", use_container_width=True):
        if not uploaded:
            st.warning("Please upload a document first.")
            return
        with st.spinner("Reading document and validating records..."):
            extracted = extract_document_data(uploaded)
            if extracted.get("error"):
                st.error(extracted["error"])
                return
            pan = extracted.get("pan", "")
            customer = fetch_customer(pan)
            if not customer:
                st.error("Record not found in database.")
                st.markdown("#### Extracted OCR Data")
                st.json(extracted)
                return
            result = validate_fields(extracted, customer)
            report = build_report(result, customer)
        show_results(extracted, customer, result, report)


if __name__ == "__main__":
    main()
