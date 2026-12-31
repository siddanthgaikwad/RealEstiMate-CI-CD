"""Smoke tests for RealEstimate (Decision Tree estimate only).

Run from the project root:
    pip install -r requirements-dev.txt
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

VALID = {
    "POSTED_BY": "Owner",
    "UNDER_CONSTRUCTION": "0",
    "RERA": "1",
    "BHK_NO": "3",
    "BHK_OR_RK": "BHK",
    "SQUARE_FT": "1200",
    "READY_TO_MOVE": "1",
    "RESALE": "0",
    "LONGITUDE": "77.2090",
    "LATITUDE": "28.6139",
}


class TestRealEstimate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app, raise_server_exceptions=False)

    def test_health_ok_and_model_loaded(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertTrue(response.json()["model_loaded"])

    def test_root_renders_form_with_disclaimer(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Enter Property Details", response.text)
        self.assertIn("Not a valuation or financial advice", response.text)

    def test_valid_predict_returns_estimate(self):
        response = self.client.post("/predict", data=VALID)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Estimated Price:", response.text)
        self.assertIn("Lakhs", response.text)

    def test_invalid_category_rejected_422(self):
        response = self.client.post("/predict", data={**VALID, "POSTED_BY": "Agent"})
        self.assertEqual(response.status_code, 422)

    def test_invalid_coordinates_rejected_422(self):
        response = self.client.post("/predict", data={**VALID, "LATITUDE": "999"})
        self.assertEqual(response.status_code, 422)
        response = self.client.post("/predict", data={**VALID, "LONGITUDE": "-999"})
        self.assertEqual(response.status_code, 422)

    def test_out_of_range_values_rejected_422(self):
        for field, value in [("BHK_NO", "0"), ("SQUARE_FT", "0"), ("RERA", "2")]:
            with self.subTest(field=field):
                response = self.client.post("/predict", data={**VALID, field: value})
                self.assertEqual(response.status_code, 422)

    def test_missing_field_rejected_422(self):
        data = {k: v for k, v in VALID.items() if k != "SQUARE_FT"}
        response = self.client.post("/predict", data=data)
        self.assertEqual(response.status_code, 422)

    def test_model_unavailable_renders_error_503(self):
        original = main.model
        main.model = None
        try:
            health = self.client.get("/health")
            self.assertEqual(health.status_code, 503)
            self.assertFalse(health.json()["model_loaded"])
            response = self.client.post("/predict", data=VALID)
            self.assertEqual(response.status_code, 503)
            self.assertIn("prediction model is currently unavailable", response.text)
        finally:
            main.model = original

    def test_predict_failure_renders_error_500(self):
        class FailingModel:
            def predict(self, _df):
                raise RuntimeError("boom")

        original = main.model
        main.model = FailingModel()
        try:
            with self.assertLogs("main", level="ERROR"):
                response = self.client.post("/predict", data=VALID)
            self.assertEqual(response.status_code, 500)
            self.assertIn("Could not generate an estimate", response.text)
            self.assertNotIn("boom", response.text)
        finally:
            main.model = original


if __name__ == "__main__":
    unittest.main()
