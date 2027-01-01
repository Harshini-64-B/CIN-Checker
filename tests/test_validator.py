import unittest
from datetime import datetime
from validator import validate_cin, validate_llpin, validate_identifier

class TestCINValidation(unittest.TestCase):

    # Synthetic CIN used for format testing.
    valid_cin = "U62011MH2020PTC123456"

    def test_valid_cin(self):
        result = validate_cin(self.valid_cin)
        self.assertTrue(result["is_valid"])

    def test_invalid_cin_length(self):
        result = validate_cin("U62011MH2020PTC12345")
        self.assertFalse(result["is_valid"])

    def test_invalid_listing_code(self):
        cin = "X" + self.valid_cin[1:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_invalid_industry_code(self):
        cin = self.valid_cin[:1] + "99999" + self.valid_cin[6:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_invalid_state_code(self):
        cin = self.valid_cin[:6] + "ZZ" + self.valid_cin[8:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_non_numeric_year(self):
        cin = self.valid_cin[:8] + "ABCD" + self.valid_cin[12:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_future_year(self):
        future_year = str(datetime.now().year + 1)
        cin = self.valid_cin[:8] + future_year + self.valid_cin[12:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_invalid_company_type(self):
        cin = self.valid_cin[:12] + "XXX" + self.valid_cin[15:]
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

    def test_non_numeric_registration_number(self):
        cin = self.valid_cin[:15] + "ABC123"
        result = validate_cin(cin)
        self.assertFalse(result["is_valid"])

class TestLLPINValidation(unittest.TestCase):

    def test_valid_llpin(self):
        result = validate_llpin("AAC-1234")
        self.assertTrue(result["is_valid"])

    def test_missing_hyphen(self):
        result = validate_llpin("AAC1234")
        self.assertFalse(result["is_valid"])

    def test_invalid_letters(self):
        result = validate_llpin("AA-1234")
        self.assertFalse(result["is_valid"])

    def test_invalid_digits(self):
        result = validate_llpin("AAC-12AB")
        self.assertFalse(result["is_valid"])

class TestIdentifierValidation(unittest.TestCase):

    def test_valid_cin_identifier(self):
        result = validate_identifier("U62011MH2020PTC123456")
        self.assertTrue(result["is_valid"])
        self.assertEqual(result["entity_type"], "CIN")

    def test_valid_llpin_identifier(self):
        result = validate_identifier("AAC-1234")
        self.assertTrue(result["is_valid"])
        self.assertEqual(result["entity_type"], "LLPIN")

    def test_empty_identifier(self):
        result = validate_identifier("")
        self.assertFalse(result["is_valid"])

    def test_unknown_identifier(self):
        result = validate_identifier("INVALID")
        self.assertFalse(result["is_valid"])
        self.assertEqual(result["entity_type"], "Unknown")

    def test_non_string_identifier(self):
        result = validate_identifier(12345)
        self.assertFalse(result["is_valid"])

if __name__ == "__main__":
    unittest.main()