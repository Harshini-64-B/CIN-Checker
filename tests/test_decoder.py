import unittest
from decoder import decode_cin

class TestCINDecoder(unittest.TestCase):

    def test_decode_valid_cin(self):

        cin = "U62011MH2020PTC123456"

        result = decode_cin(cin)

        self.assertEqual(result["identifier_type"], "CIN")
        self.assertEqual(result["listing_status"], "Unlisted")
        self.assertEqual(result["industry_code"], "62011")
        self.assertEqual(result["state"], "Maharashtra")
        self.assertEqual(result["incorporation_year"], 2020)
        self.assertEqual(
            result["company_type"],
            "Private limited Indian non-government company"
        )
        self.assertEqual(result["registration_number"], "123456")

if __name__ == "__main__":
    unittest.main()
