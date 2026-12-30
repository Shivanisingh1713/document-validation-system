def build_report(result: dict, customer: dict) -> dict:
    matches = result["matches"]
    score = round(matches / 3 * 100)
    if result["status"] == "PASS":
        summary = f"Customer identity verified successfully for {customer['name']}. All 3 fields match database records."
    elif result["status"] == "REVIEW REQUIRED":
        summary = f"Partial match for {customer['name']}: {matches} of 3 fields match. Manual review is recommended."
    else:
        summary = "The extracted data has major discrepancies with the database record. Validation failed."
    return {"score": score, "summary": summary}
