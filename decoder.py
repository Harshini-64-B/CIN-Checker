from validator import LISTING_STATUS_CODES, COMPANY_TYPE_CODES
from datasets.state_codes import STATE_CODES


def decode_cin(cin):
    """
    Decode a CIN that has already passed validation.
    """

    cin = cin.strip().upper()

    listing_code = cin[0]
    industry_code = cin[1:6]
    state_code = cin[6:8]
    year_code = cin[8:12]
    company_code = cin[12:15]
    registration_number = cin[15:21]

    return {
        "identifier_type": "CIN",
        "listing_status": LISTING_STATUS_CODES[listing_code],
        "industry_code": industry_code,
        "state": STATE_CODES[state_code],
        "incorporation_year": int(year_code),
        "company_type": COMPANY_TYPE_CODES[company_code],
        "registration_number": registration_number
    }
