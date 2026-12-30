import re


def _normalize(value: str) -> str:
    return re.sub(r"\s+", "", (value or "").upper())


def validate_fields(extracted: dict, customer: dict) -> dict:
    comparisons, matches = [], 0
    for field, label in (("pan", "PAN"), ("name", "Name"), ("dob", "DOB")):
        is_match = _normalize(extracted.get(field)) == _normalize(customer.get(field))
        matches += int(is_match)
        comparisons.append({"Field": label, "Extracted": extracted.get(field) or "Not detected",
                            "Database": customer.get(field), "Result": " Match" if is_match else " Mismatch"})
    status = "PASS" if matches == 3 else "REVIEW REQUIRED" if matches >= 1 else "FAILED"
    return {"status": status, "matches": matches, "comparisons": comparisons}
