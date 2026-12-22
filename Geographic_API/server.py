from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from app import CATEGORIES, load_fixture
from connectors.osm import fetch

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/static")


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "code.html")


@app.get("/style.css")
def stylesheet():
    return send_from_directory(FRONTEND_DIR, "style.css")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "message": "Geographic API backend is running."})


@app.post("/api/discover")
def discover():
    payload = request.get_json(silent=True) or {}

    city = str(payload.get("location", payload.get("city", ""))).strip()
    city_key = city.lower()
    category = str(payload.get("category", "")).strip().lower()
    mode = str(payload.get("mode", "fixture")).strip().lower()
    dietary_preference = str(payload.get("dietary_preference", "any")).strip().lower()
    limit = payload.get("limit", 5)

    if not city:
        return jsonify({"error": "Enter an Indian city, district, or locality."}), 400
    if category not in CATEGORIES:
        return jsonify({"error": "Choose a supported category."}), 400
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        return jsonify({"error": "Record limit must be an integer from 1 to 100."}), 400
    if dietary_preference not in {"any", "vegetarian", "non_vegetarian"}:
        return jsonify({"error": "Choose Any, Vegetarian, or Non-vegetarian."}), 400
    if dietary_preference != "any" and category not in {"restaurant", "cafe"}:
        return jsonify({"error": "Dietary filtering is available only for restaurants and cafes."}), 400

    try:
        if mode == "fixture":
            if dietary_preference != "any":
                return jsonify({"error": "Dietary tags are not included in the sample fixture files. Select Live Mode to use the vegetarian/non-vegetarian filter."}), 400
            if city_key not in ("pune", "goa"):
                return jsonify({"error": "Fixture Mode currently contains sample data only for Pune and Goa. Select Live Mode to search anywhere in India."}), 400
            records = load_fixture(city_key, category, limit)
            source = "Fixture data"
        elif mode == "live":
            records = fetch(city, category, limit, dietary_preference)
            source = "OpenStreetMap live data"
        else:
            return jsonify({"error": "Mode must be fixture or live."}), 400

        return jsonify({
            "success": True,
            "city": city.title(),
            "location": city.title(),
            "category": category,
            "dietary_preference": dietary_preference,
            "mode": mode,
            "source": source,
            "count": len(records),
            "records": records,
            "attribution": "© OpenStreetMap contributors" if mode == "live" else None,
        })
    except (ValueError, RuntimeError, OSError) as exc:
        return jsonify({"error": str(exc)}), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
