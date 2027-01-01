import unittest
from app import app

class TestFlaskAPI(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_100_identifiers(self):
        identifiers = (
            [f"U62011MH2020PTC{i:06d}" for i in range(1, 41)]
            + [f"AAC-{i:04d}" for i in range(1, 31)]
            + [f"AAC{i:04d}" for i in range(1, 16)]
            + [f"INVALID{i}" for i in range(1, 16)]
        )

        response = self.client.post(
            "/api/validate", json={"identifiers": identifiers}
        )
        self.assertEqual(response.status_code, 200)

        results = response.get_json()["results"]
        self.assertEqual(len(results), 100)
        self.assertEqual(
            sum(r["validation"]["is_valid"] for r in results), 70
        )
        self.assertEqual(
            sum("decoded" in r for r in results), 40
        )

    def test_missing_identifiers_key(self):
        response = self.client.post("/api/validate", json={})
        self.assertEqual(response.status_code, 400)

    def test_empty_identifier_list(self):
        response = self.client.post(
            "/api/validate", json={"identifiers": []}
        )
        self.assertEqual(response.status_code, 400)

    def test_identifiers_is_not_a_list(self):
        response = self.client.post(
            "/api/validate", json={"identifiers": "AAC-1234"}
        )
        self.assertEqual(response.status_code, 400)

    def test_malformed_json(self):
        response = self.client.post(
            "/api/validate",
            data='{"identifiers": [',
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_non_string_values_do_not_crash_batch(self):
        response = self.client.post(
            "/api/validate",
            json={"identifiers": ["AAC-1234", 12345, None, "INVALID"]}
        )
        self.assertEqual(response.status_code, 200)
        results = response.get_json()["results"]
        self.assertEqual(len(results), 4)
        self.assertTrue(results[0]["validation"]["is_valid"])
        self.assertFalse(results[1]["validation"]["is_valid"])
        self.assertFalse(results[2]["validation"]["is_valid"])
        self.assertFalse(results[3]["validation"]["is_valid"])

    def test_duplicate_identifiers_are_processed_independently(self):
        response = self.client.post(
            "/api/validate",
            json={"identifiers": ["AAC-1234", "AAC-1234"]}
        )
        self.assertEqual(response.status_code, 200)
        results = response.get_json()["results"]
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r["validation"]["is_valid"] for r in results))

if __name__ == "__main__":
    unittest.main()
