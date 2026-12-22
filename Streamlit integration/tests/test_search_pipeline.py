
import io
import json
import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch

from pipeline.runner import run_search
from pipeline.validation import validate_search
from connectors.search_connector import find_city
from pipeline.job_manager import OUTPUT_DIR
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def reply(data):
    return io.BytesIO(json.dumps(data).encode())


def fake_server(broken=None):
    """Fake OpenStreetMap, so tests never use the internet."""
    def open_url(request, timeout):
        url = request.full_url
        if broken and broken in url:
            raise OSError("server down")
        if "nominatim" in url:
            return reply([{"addresstype": "city", "boundingbox": ["18.4", "18.6", "73.7", "74.0"]}])
        return reply({"elements": [{"lat": 18.52, "lon": 73.85,
                                    "tags": {"name": "Sample Cafe", "amenity": "cafe"}}]})
    return open_url


class TestSearchPipeline(unittest.TestCase):

    def setUp(self):
        self.parameters = {
            "country": "India",
            "city": "Pune",
            "industry": "Technology",
            "keyword": "",
            "source": "Fixture",
            "limit": 10,
            "fixture": "sample"
        }

    def test_blank_city_rejected(self):
        params = self.parameters.copy()
        params["city"] = ""

        response = run_search(params)

        self.assertFalse(response["success"])
        self.assertIsNone(response["job"])

    def test_limit_101_rejected(self):
        params = self.parameters.copy()
        params["limit"] = 101

        response = run_search(params)

        self.assertFalse(response["success"])
        self.assertIsNone(response["job"])

    def test_valid_fixture_search(self):
        params = self.parameters.copy()

        response = run_search(params)

        self.assertTrue(response["success"])
        self.assertEqual(len(response["results"]), 3)
        self.assertEqual(response["job"]["accepted"], 3)
        self.assertIsNotNone(response["job"])
        self.assertEqual(response["job"]["status"], "completed")

    def test_empty_fixture(self):
        params = self.parameters.copy()
        params["fixture"] = "empty"

        response = run_search(params)

        self.assertTrue(response["success"])
        self.assertEqual(len(response["results"]), 0)
        self.assertEqual(response["job"]["accepted"], 0)

    def test_timeout(self):
        params = self.parameters.copy()
        params["source"] = "Timeout Test"

        response = run_search(params)

        self.assertFalse(response["success"])
        self.assertEqual(response["job"]["status"], "failed")
        self.assertIn("timeout", response["error"].lower())

    def run_live(self, fake, **changes):
        find_city.cache_clear()
        params = dict(self.parameters, source="Live", industry="Food", **changes)
        with patch("urllib.request.urlopen", side_effect=fake):
            return run_search(params)

    def test_live_search_returns_location(self):
        response = self.run_live(fake_server())

        self.assertTrue(response["success"])
        self.assertEqual(response["results"][0]["latitude"], 18.52)

    def test_live_uses_next_server_when_first_fails(self):
        response = self.run_live(fake_server(broken="overpass-api.de"))

        self.assertEqual(response["job"]["accepted"], 1)

    def test_live_unknown_city_creates_no_job(self):
        response = self.run_live(lambda request, timeout: reply([]), city="Qwxz")

        self.assertIsNone(response["job"])
        self.assertIn("not found", response["error"])

    def test_live_timeout_marks_job_failed(self):
        response = self.run_live(TimeoutError)

        self.assertEqual(response["job"]["status"], "failed")


    def test_results_are_saved_with_the_job(self):
        response = run_search(self.parameters.copy())
        path = OUTPUT_DIR / f"{response['job']['job_id']}.json"
        saved = json.loads(path.read_text(encoding="utf-8"))

        self.assertEqual(len(saved["results"]), 3)
        self.assertEqual(saved["results"][0]["score"], 40)

    def test_page_blank_city_shows_error(self):
        page = AppTest.from_file(APP, default_timeout=30).run()
        page.button[0].click().run()

        self.assertFalse(page.exception)
        self.assertIn("city", page.error[0].value)


    def test_output_matches_fixture_file(self):
        fixture = Path(APP).parent / "fixtures" / "sample_businesses.json"
        expected = [r["business_name"] for r in json.loads(fixture.read_text(encoding="utf-8"))]
        response = run_search(self.parameters.copy())

        self.assertEqual([r["business_name"] for r in response["results"]], expected)
        self.assertEqual(response["job"]["total_found"], 3)

    def test_backup_search_is_reported(self):
        def open_url(request, timeout):
            url = request.full_url
            if "nominatim" not in url:
                raise OSError("server down")
            if "extratags" in url:
                return reply([{"name": "Sample Cafe", "lat": "18.5", "lon": "73.8", "type": "cafe"}])
            return reply([{"addresstype": "city", "boundingbox": ["18.4", "18.6", "73.7", "74.0"]}])

        response = self.run_live(open_url)

        self.assertEqual(response["job"]["accepted"], 1)
        self.assertIn("backup", response["job"]["warning"])


if __name__ == "__main__":
    unittest.main()
