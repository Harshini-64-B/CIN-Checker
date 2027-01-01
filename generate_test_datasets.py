from pathlib import Path
import random
import csv

OUTPUT_DIR = Path(__file__).parent / "test_data"
BASE_CIN = "U62011MH2020PTC123456"

def make_invalid_cin(index, variant):
    cin = list(BASE_CIN)

    if variant == "listing_status":
        cin[0] = "X"
    elif variant == "industry_code":
        cin[1:6] = list("99999")
    elif variant == "state_code":
        cin[6:8] = list("ZZ")
    elif variant == "year_non_numeric":
        cin[8:12] = list("AB12")
    elif variant == "future_year":
        from datetime import datetime
        cin[8:12] = list(str(datetime.now().year + 1))
    elif variant == "company_type":
        cin[12:15] = list("XXX")
    elif variant == "registration_number":
        cin[15:21] = list("ABC123")
    elif variant == "length":
        return BASE_CIN[:-1]
    return "".join(cin)

def build_dataset(size, seed=20261231):
    rng = random.Random(seed + size)
    rows = []

    valid_cin_count = int(size * 0.15)
    valid_llpin_count = int(size * 0.05)
    invalid_count = size - valid_cin_count - valid_llpin_count

    # Valid-format synthetic CINs. These test format/decoding, not MCA existence.
    for i in range(1, valid_cin_count + 1):
        rows.append({
            "identifier": f"U62011MH2020PTC{i:06d}",
            "expected_valid": True,
            "expected_entity_type": "CIN",
            "category": "valid_cin"
        })

    # Valid-format LLPINs. These test format only, not MCA existence.
    for i in range(1, valid_llpin_count + 1):
        rows.append({
            "identifier": f"AAC-{i:04d}",
            "expected_valid": True,
            "expected_entity_type": "LLPIN",
            "category": "valid_llpin"
        })

    invalid_variants = [
        "listing_status",
        "industry_code",
        "state_code",
        "year_non_numeric",
        "future_year",
        "company_type",
        "registration_number",
        "length",
    ]

    # 70% of the complete batch is invalid CIN-like input, split across fields.
    invalid_cin_count = int(size * 0.70)
    for i in range(invalid_cin_count):
        variant = invalid_variants[i % len(invalid_variants)]
        value = make_invalid_cin(i, variant)
        rows.append({
            "identifier": value,
            "expected_valid": False,
            "expected_entity_type": "CIN" if len(value) == 21 else "Unknown",
            "category": f"invalid_cin_{variant}"
        })

    # 5% malformed LLPINs (the remaining invalid share).
    malformed_llpin_count = int(size * 0.05)
    malformed_patterns = [
        lambda i: f"AAC{i:04d}",       # missing hyphen
        lambda i: f"AA-{i:04d}",       # only two letters
        lambda i: f"AAC-{i % 100:02d}A{i % 10}", # letter in numeric section
        lambda i: f"1AC-{i:04d}",      # digit in letter section
    ]
    for i in range(malformed_llpin_count):
        value = malformed_patterns[i % len(malformed_patterns)](i + 1)
        rows.append({
            "identifier": value,
            "expected_valid": False,
            "expected_entity_type": "LLPIN" if (
                (len(value) == 8 and value[:3].isalpha() and value[3] == "-")
                or (len(value) == 7 and value[:3].isalpha() and value[3:].isdigit())
            ) else "Unknown",
            "category": "invalid_llpin"
        })

    # Remaining 5% are unrelated/unrecognized strings.
    while len(rows) < size:
        i = len(rows) + 1
        rows.append({
            "identifier": f"NOT_AN_ID_{i:05d}",
            "expected_valid": False,
            "expected_entity_type": "Unknown",
            "category": "unrecognized_input"
        })

    rows = rows[:size]
    rng.shuffle(rows)
    return rows

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "identifier", "expected_valid", "expected_entity_type", "category"
    ]

    for size in (500, 1000, 2000, 5000):
        rows = build_dataset(size)
        path = OUTPUT_DIR / f"identifiers_{size}.csv"

        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        print(f"Created {path} ({len(rows)} rows)")

if __name__ == "__main__":
    main()
