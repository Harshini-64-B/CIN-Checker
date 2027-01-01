from datetime import datetime
import re
from datasets.nic_codes import NIC_CODES
from datasets.state_codes import STATE_CODES

# Documented CIN ownership/company-type codes.
COMPANY_TYPE_CODES = {
    "GOI": "Union Government company",
    "SGC": "State Government company",
    "PLC": "Public limited Indian non-government company",
    "PTC": "Private limited Indian non-government company",
    "FLC": "Public limited foreign company incorporated in India",
    "FTC": "Private limited foreign company incorporated in India",
    "ULL": "Unlimited liability public company",
    "ULT": "Unlimited liability private company",
    "GAP": "Guarantee and Association public",
    "GAT": "Guarantee and Association private",
    "NPL": "Section 25 company",
}

LISTING_STATUS_CODES = {
    "L": "Listed",
    "U": "Unlisted",
}

def validate_cin(cin):
    """Validate the structure and encoded fields of a CIN."""

    cin = cin.strip().upper()
    errors = []

    if len(cin) != 21:
        return {
            "identifier": cin,
            "entity_type": "CIN",
            "is_valid": False,
            "message": "Invalid CIN length. Expected 21 characters.",
            "errors": ["CIN must contain exactly 21 characters."],
            "details": None,
        }

    # Split the CIN into its six sections.
    listing_code = cin[0]
    industry_code = cin[1:6]
    state_code = cin[6:8]
    year_code = cin[8:12]
    company_code = cin[12:15]
    registration_number = cin[15:21]

    # 1. Listing status: character 1.
    if listing_code not in LISTING_STATUS_CODES:
        errors.append("Invalid listing code. Use L or U.")

    # 2. Industry code: characters 2-6.
    if not industry_code.isdigit():
        errors.append("Invalid industry code. Expected 5 digits.")
    elif industry_code not in NIC_CODES:
        errors.append("Invalid industry code. Not found in NIC-2004/2008.")

    # 3. State code: characters 7-8.
    if state_code not in STATE_CODES:
        errors.append("Invalid state code. Check the official 2-letter state code.")

    # 4. Incorporation year: characters 9-12.
    if not year_code.isdigit():
        errors.append("Invalid incorporation year. Expected 4 digits.")
    else:
        year = int(year_code)
        current_year = datetime.now().year

        if year < 1850 or year > current_year:
            errors.append(
                f"Invalid incorporation year. Year should be in the range 1850-{current_year}."
            )

    # 5. Company type: characters 13-15.
    if company_code not in COMPANY_TYPE_CODES:
        errors.append("Invalid company type. Check the official 3-letter company code.")

    # 6. ROC registration number: characters 16-21.
    if not registration_number.isdigit():
        errors.append("Invalid registration number. Expected 6 digits.")

    if errors:
        return {
            "identifier": cin,
            "entity_type": "CIN",
            "is_valid": False,
            "message": "Invalid CIN format. Please correct the highlighted fields.",
            "errors": errors,
            "details": None,
        }

    details = {
        "listing_status": LISTING_STATUS_CODES[listing_code],
        "industry_code": industry_code,
        "state_code": state_code,
        "state": STATE_CODES[state_code],
        "incorporation_year": int(year_code),
        "company_type_code": company_code,
        "company_type": COMPANY_TYPE_CODES[company_code],
        "registration_number": registration_number,
    }

    return {
        "identifier": cin,
        "entity_type": "CIN",
        "is_valid": True,
        "message": "Valid CIN format. MCA registration not verified.",
        "errors": [],
        "details": details,
    }

def validate_llpin(llpin):
    """Validate the standard LLPIN structure."""

    llpin = llpin.strip().upper()

    if not re.fullmatch(r"[A-Z]{3}-[0-9]{4}", llpin):
        return {
            "identifier": llpin,
            "entity_type": "LLPIN",
            "is_valid": False,
            "message": "Invalid LLPIN. Expected format: AAA-1234.",
            "errors": ["Use 3 letters, a hyphen, and 4 digits."],
            "details": None,
        }

    return {
        "identifier": llpin,
        "entity_type": "LLPIN",
        "is_valid": True,
        "message": "Valid LLPIN format. MCA registration not verified.",
        "errors": [],
        "details": {
            "llpin": llpin,
        },
    }

def validate_identifier(identifier):

    if not isinstance(identifier, str):
        return {
            "identifier": identifier,
            "entity_type": "Unknown",
            "is_valid": False,
            "errors": ["Please enter a valid CIN or LLPIN."],
            "message": "Invalid input."
        }

    identifier = identifier.strip().upper()

    if not identifier:
        return {
            "identifier": identifier,
            "entity_type": "Unknown",
            "is_valid": False,
            "errors": ["Please enter a CIN or LLPIN."],
            "message": "Empty input."
        }

    if len(identifier) == 21:
        return validate_cin(identifier)

    # Recognize LLPIN-like inputs, including missing or malformed separators.
    if (
        re.fullmatch(r"[A-Z]{3}-?[0-9]{4}", identifier)
        or re.fullmatch(r"[A-Z]{3}-[A-Z0-9]{4}", identifier)
    ):
        return validate_llpin(identifier)

    return {
        "identifier": identifier,
        "entity_type": "Unknown",
        "is_valid": False,
        "errors": ["Please enter a valid CIN (21 characters) or LLPIN (AAA-1234)."],
        "message": "Invalid input."
    }

