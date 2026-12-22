import json
import time
from functools import lru_cache
from pathlib import Path

import requests

# Use regional/global public Overpass instances. The Asia mirror is first because
# this project only queries Pune and Goa. Public instances can still be busy.
OVERPASS_URLS = [
    "https://ovp.dresel.systems/api-as/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]
REQUEST_TIMEOUT = (10, 60)  # connect timeout, read timeout
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
GEOCODE_TIMEOUT = (10, 20)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "osm_mapping.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    CONFIG = json.load(file)


def _retry_delay(response, status):
    retry_after = response.headers.get("Retry-After", "")
    try:
        return min(max(float(retry_after), 1), 15) if retry_after else (
            5 if status == 429 else 3
        )
    except (TypeError, ValueError):
        return 5 if status == 429 else 3


def _post_query(query):
    """Try known Overpass instances; never fabricate records on failure."""
    errors = []

    for endpoint in OVERPASS_URLS:
        try:
            response = requests.post(
                endpoint,
                data={"data": query},
                headers={
                    "User-Agent": "Day03GeographicAPI/1.1 (educational project)",
                    "Accept": "application/json",
                },
                timeout=REQUEST_TIMEOUT,
            )

            if response.status_code in (429, 502, 503, 504):
                # One polite retry on this endpoint, then fail over.
                delay = _retry_delay(response, response.status_code)
                time.sleep(delay)
                response = requests.post(
                    endpoint,
                    data={"data": query},
                    headers={
                        "User-Agent": "Day03GeographicAPI/1.1 (educational project)",
                        "Accept": "application/json",
                    },
                    timeout=REQUEST_TIMEOUT,
                )

            response.raise_for_status()
            payload = response.json()

            if not isinstance(payload, dict) or not isinstance(
                payload.get("elements", []), list
            ):
                raise RuntimeError("Overpass returned an unexpected response format.")

            return payload

        except (requests.exceptions.RequestException, ValueError, RuntimeError) as exc:
            errors.append(f"{endpoint}: {exc}")

    details = " | ".join(errors)
    raise RuntimeError(
        "Live geographic data is temporarily unavailable from the configured "
        f"Overpass servers. Please try again later. Details: {details}"
    )


@lru_cache(maxsize=256)
def geocode_indian_location(location):
    """Resolve a city/district/locality in India to a bounding box."""
    location = str(location).strip()
    if not location:
        raise ValueError("Enter an Indian city, district, or locality.")

    try:
        response = requests.get(
            NOMINATIM_URL,
            params={
            "q": location,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "in",
            "addressdetails": 1,
        },
            headers={
                "User-Agent": "GeoDiscoverEducationalProject/2.0 (OpenStreetMap data discovery)"
            },
            timeout=GEOCODE_TIMEOUT,
        )
        response.raise_for_status()
        results = response.json()
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Could not look up the Indian location right now: {exc}") from exc
    except ValueError as exc:
        raise RuntimeError("The location service returned invalid JSON.") from exc
    if not isinstance(results, list) or not results:
        raise ValueError(
            f'Could not find "{location}" in India. Check the spelling or try a nearby city/district.'
        )

    # Nominatim bbox order: south, north, west, east.
    bounds = results[0].get("boundingbox")
    if not isinstance(bounds, list) or len(bounds) != 4:
        raise RuntimeError("The location service did not return a usable boundary.")
    south, north, west, east = (float(value) for value in bounds)
    if not (-90 <= south <= north <= 90 and -180 <= west <= east <= 180):
        raise RuntimeError("The location service returned invalid geographic bounds.")
    return (south, west, north, east)


def fetch(location, category, limit, dietary_preference="any"):
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    category_names = {name.lower(): name for name in CONFIG["categories"]}
    category_key = category_names.get(str(category).strip().lower())
    if category_key is None:
        raise ValueError(f"Unsupported category: {category}")

    dietary_preference = str(dietary_preference or "any").strip().lower()
    if dietary_preference not in {"any", "vegetarian", "non_vegetarian"}:
        raise ValueError("Dietary preference must be any, vegetarian, or non_vegetarian.")
    if dietary_preference != "any" and category_key not in {"restaurant", "cafe"}:
        raise ValueError("Dietary filtering is available only for restaurants and cafes.")

    bbox = geocode_indian_location(str(location).strip())
    tag = CONFIG["categories"][category_key]
    south, west, north, east = bbox

    # Dietary tags are incomplete in OpenStreetMap. When a preference is
    # selected, retrieve a larger candidate set, then keep only explicitly
    # tagged matches instead of guessing from a place's name or cuisine.
    candidate_limit = min(max(limit * 10, 50), 1000) if dietary_preference != "any" else limit
    query = f"""
    [out:json][timeout:50];
    (
      node["{tag['key']}"="{tag['value']}"]({south},{west},{north},{east});
      way["{tag['key']}"="{tag['value']}"]({south},{west},{north},{east});
      relation["{tag['key']}"="{tag['value']}"]({south},{west},{north},{east});
    );
    out center tags {candidate_limit};
    """

    data = _post_query(query)
    records = []
    for element in data.get("elements", []):
        tags = element.get("tags", {})
        if dietary_preference != "any":
            diet_value = str(tags.get("diet:vegetarian", tags.get("vegetarian", ""))).lower()
            if dietary_preference == "vegetarian" and diet_value not in {"yes", "only"}:
                continue
            if dietary_preference == "non_vegetarian" and diet_value != "no":
                continue
        coordinates = element.get("center", element)
        latitude = coordinates.get("lat")
        longitude = coordinates.get("lon")
        if latitude is None or longitude is None:
            continue
        records.append({
            "source_id": f"{element.get('type', 'element')}/{element.get('id', 'unknown')}",
            "source": "OpenStreetMap",
            "name": tags.get("name") or "Unnamed location",
            "city": str(location).strip(),
            "category": category_key,
            "dietary_status": (
                "vegetarian" if str(tags.get("diet:vegetarian", tags.get("vegetarian", ""))).lower() in {"yes", "only"}
                else "non_vegetarian" if str(tags.get("diet:vegetarian", tags.get("vegetarian", ""))).lower() == "no"
                else "unspecified"
            ),
            "latitude": latitude,
            "longitude": longitude,
            "tags": tags,
            "attribution": "© OpenStreetMap contributors",
        })
        if len(records) >= limit:
            break
    return records
