import unittest
from unittest.mock import patch

import requests

from connectors.osm import fetch, geocode_indian_location


class TestOSMConnector(unittest.TestCase):
    @patch("connectors.osm.geocode_indian_location", return_value=(14.9, 73.68, 15.8, 74.25))
    @patch("connectors.osm._post_query")
    def test_goa_hospital_query_and_mapping(self, mock_query, mock_geocode):
        mock_query.return_value = {"elements": []}

        fetch("Goa", "hospital", 3)
        mock_geocode.assert_called_once_with("Goa")

        query = mock_query.call_args.args[0]
        self.assertIn('["amenity"="hospital"]', query)
        self.assertIn("(14.9,73.68,15.8,74.25)", query)
        self.assertIn("out center tags 3;", query)

    @patch("connectors.osm.geocode_indian_location", return_value=(18.4, 73.7, 18.65, 74.0))
    @patch("connectors.osm._post_query")
    def test_record_limit_is_enforced(self, mock_query, mock_geocode):
        mock_query.return_value = {
            "elements": [
                {"type": "node", "id": i, "lat": 18.5, "lon": 73.8,
                 "tags": {"name": f"Place {i}", "amenity": "restaurant"}}
                for i in range(5)
            ]
        }

        records = fetch("Pune", "restaurant", 2)
        self.assertEqual(len(records), 2)

    @patch("connectors.osm.geocode_indian_location", return_value=(19.0, 72.7, 19.3, 73.1))
    @patch("connectors.osm._post_query")
    def test_any_indian_city_can_be_searched(self, mock_query, mock_geocode):
        mock_query.return_value = {"elements": []}
        self.assertEqual(fetch("Mumbai", "restaurant", 2), [])
        mock_geocode.assert_called_once_with("Mumbai")
        query = mock_query.call_args.args[0]
        self.assertIn("(19.0,72.7,19.3,73.1)", query)

    def test_empty_location_is_rejected(self):
        with self.assertRaises(ValueError):
            fetch("", "restaurant", 2)

    @patch("connectors.osm.requests.get")
    def test_geocoder_restricts_search_to_india(self, mock_get):
        response = requests.Response()
        response.status_code = 200
        response._content = b'[{"boundingbox":["19.0","19.3","72.7","73.1"]}]'
        mock_get.return_value = response
        geocode_indian_location.cache_clear()
        bounds = geocode_indian_location("Mumbai")
        self.assertEqual(bounds, (19.0, 72.7, 19.3, 73.1))
        self.assertEqual(mock_get.call_args.kwargs["params"]["countrycodes"], "in")
        geocode_indian_location.cache_clear()

    def test_invalid_category(self):
        with self.assertRaises(ValueError):
            fetch("Pune", "cinema", 2)

    def test_invalid_limit(self):
        for value in (0, -1, 1.5, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    fetch("Pune", "restaurant", value)

    @patch("connectors.osm.time.sleep")
    @patch("connectors.osm.requests.post")
    def test_failover_after_primary_failure(self, mock_post, mock_sleep):
        success = requests.Response()
        success.status_code = 200
        success._content = b'{"elements": []}'
        success.headers["Content-Type"] = "application/json"

        mock_post.side_effect = [
            requests.exceptions.Timeout("primary timed out"),
            success,
        ]

        from connectors.osm import _post_query
        result = _post_query("[out:json];node(1);out;")

        self.assertEqual(result, {"elements": []})
        self.assertEqual(mock_post.call_count, 2)


    @patch("connectors.osm.geocode_indian_location", return_value=(18.4, 73.7, 18.65, 74.0))
    @patch("connectors.osm._post_query")
    def test_vegetarian_filter_keeps_explicitly_tagged_places(self, mock_query, mock_geocode):
        mock_query.return_value = {"elements": [
            {"type": "node", "id": 1, "lat": 18.5, "lon": 73.8,
             "tags": {"name": "Veg Place", "amenity": "restaurant", "vegetarian": "yes"}},
            {"type": "node", "id": 2, "lat": 18.5, "lon": 73.8,
             "tags": {"name": "Unknown Place", "amenity": "restaurant"}},
            {"type": "node", "id": 3, "lat": 18.5, "lon": 73.8,
             "tags": {"name": "Non Veg Place", "amenity": "restaurant", "vegetarian": "no"}},
        ]}
        records = fetch("Pune", "restaurant", 5, "vegetarian")
        self.assertEqual([record["name"] for record in records], ["Veg Place"])
        self.assertEqual(records[0]["dietary_status"], "vegetarian")

    @patch("connectors.osm.geocode_indian_location", return_value=(18.4, 73.7, 18.65, 74.0))
    @patch("connectors.osm._post_query")
    def test_non_vegetarian_filter_keeps_explicit_no_tag(self, mock_query, mock_geocode):
        mock_query.return_value = {"elements": [
            {"type": "node", "id": 1, "lat": 18.5, "lon": 73.8,
             "tags": {"name": "Veg Place", "amenity": "restaurant", "vegetarian": "yes"}},
            {"type": "node", "id": 2, "lat": 18.5, "lon": 73.8,
             "tags": {"name": "Non Veg Place", "amenity": "restaurant", "vegetarian": "no"}},
        ]}
        records = fetch("Pune", "restaurant", 5, "non_vegetarian")
        self.assertEqual([record["name"] for record in records], ["Non Veg Place"])
        self.assertEqual(records[0]["dietary_status"], "non_vegetarian")

    def test_dietary_filter_not_allowed_for_hospitals(self):
        with self.assertRaises(ValueError):
            fetch("Pune", "hospital", 5, "vegetarian")


if __name__ == "__main__":
    unittest.main()
