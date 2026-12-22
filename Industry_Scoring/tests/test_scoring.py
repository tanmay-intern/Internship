import unittest

from scoring import DEFAULT_WEIGHTS, score_business, validate_weights

class ScoringTests(unittest.TestCase):
    def test_full_match_scores_100(self):
        record = {
            "business_name": "Rental Business",
            "industry_text": "rental equipment",
            "product_service": "Service",
            "geography_matched": True,
            "contact": "hello@example.com",
        }
        self.assertEqual(score_business(record)["score"], 100)

    def test_missing_contact_scores_90(self):
        record = {
            "business_name": "Rental Business",
            "industry_text": "rental equipment",
            "product_service": "Service",
            "geography_matched": True,
            "contact": "",
        }
        self.assertEqual(score_business(record)["score"], 90)

    def test_missing_contact_and_geography_scores_70(self):
        record = {
            "business_name": "Manufacturing Business",
            "industry_text": "manufacturing production",
            "product_service": "Product",
            "geography_matched": False,
            "contact": "",
        }
        self.assertEqual(score_business(record)["score"], 70)

    def test_unknown_industry_gets_no_industry_or_product_points(self):
        record = {
            "business_name": "Unknown Business",
            "industry_text": "general local business",
            "product_service": "Product",
            "geography_matched": True,
            "contact": "hello@example.com",
        }
        result = score_business(record)
        self.assertEqual(result["industry"], "Unknown")
        self.assertEqual(result["product_service"], "Unknown")
        self.assertEqual(result["score"], 30)

    def test_invalid_weights_rejected(self):
        invalid = dict(DEFAULT_WEIGHTS)
        invalid["industry"] = 39
        with self.assertRaises(ValueError):
            validate_weights(invalid)

    def test_negative_weights_rejected(self):
        invalid = dict(DEFAULT_WEIGHTS)
        invalid["industry"] = -1
        with self.assertRaises(ValueError):
            validate_weights(invalid)

if __name__ == "__main__":
    unittest.main()
