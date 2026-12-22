"""Data sources: local fixture files, or live OpenStreetMap data (no API key)."""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent.parent / "fixtures"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"   # finds the city
OVERPASS_URLS = [                                              # finds businesses; tried in order
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
USER_AGENT = "business-search-internship-app/2.0"
PLACE_TYPES = {"city", "town", "village", "municipality", "state", "county", "province",
               "region", "state_district", "city_district", "suburb"}

# industry -> (OpenStreetMap tag filter, simple search word for the backup search)
INDUSTRIES = {
    "Technology": ('["office"~"^(it|telecommunication)$"]', "software company"),
    "Food": ('["amenity"~"^(restaurant|cafe|fast_food)$"]', "restaurant"),
    "Retail": ('["shop"]', "supermarket"),
    "Healthcare": ('["amenity"~"^(hospital|clinic|doctors|pharmacy)$"]', "hospital"),
    "Education": ('["amenity"~"^(school|college|university)$"]', "school"),
    "Manufacturing": ('["man_made"="works"]', "factory"),
    "Other": ('["office"="company"]', "company"),
}


class SearchTimeoutError(Exception):
    """Raised when a search source times out."""


class CityNotFoundError(ValueError):
    """Raised when OpenStreetMap has no such city in the country."""


_last_nominatim_call = 0.0


def _get_json(url, data=None, timeout=20):
    body = urllib.parse.urlencode(data).encode() if data else None
    request = urllib.request.Request(url, data=body, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def _nominatim(**params):
    """Call Nominatim, at most once per second (its usage policy)."""
    global _last_nominatim_call
    time.sleep(max(0.0, 1.0 - (time.monotonic() - _last_nominatim_call)))
    _last_nominatim_call = time.monotonic()
    url = NOMINATIM_URL + "?" + urllib.parse.urlencode({"format": "jsonv2", "accept-language": "en", **params})
    try:
        return _get_json(url)
    except TimeoutError as exc:
        raise SearchTimeoutError("Finding the city timed out. Try again.") from exc
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"City lookup returned HTTP {exc.code}. Wait a minute and try again.") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach OpenStreetMap: {exc.reason}") from exc


@lru_cache(maxsize=128)
def find_city(city, country):
    """Return the city's bounding box as (south, west, north, east)."""
    for place in _nominatim(q=f"{city}, {country}", limit=5):
        if place.get("addresstype") in PLACE_TYPES:
            south, north, west, east = (float(n) for n in place["boundingbox"])
            return south, west, north, east
    raise CityNotFoundError(f"City '{city}' was not found in {country}. Check the spelling.")


def _record(params, name, description, tags, latitude, longitude):
    address = " ".join(tags.get(k, "") for k in ("addr:housenumber", "addr:street", "addr:suburb", "addr:postcode"))
    return {
        "business_name": name,
        # City, country and industry come from the search itself.
        "city": params["city"], "country": params["country"], "industry": params["industry"],
        "description": tags.get("description") or description,
        "phone": tags.get("phone") or tags.get("contact:phone") or "",
        "website": tags.get("website") or tags.get("contact:website") or "",
        "address": " ".join(address.split()),
        "latitude": latitude, "longitude": longitude,
        "source": "Live",
    }


def _overpass(params, box, keyword):
    """Ask each public server in turn until one answers."""
    name_filter = f'["name"~"{keyword}",i]' if keyword else '["name"]'
    area = ",".join(str(n) for n in box)
    query = (f"[out:json][timeout:15];nwr{INDUSTRIES[params['industry']][0]}{name_filter}({area});"
             f"out center {params.get('limit', 10)};")
    problems = []
    for url in OVERPASS_URLS:
        host = urllib.parse.urlparse(url).netloc
        try:
            payload = _get_json(url, {"data": query})
            if payload.get("remark"):
                raise RuntimeError(payload["remark"])
        except (OSError, ValueError, RuntimeError) as exc:  # network, bad JSON, server error
            problems.append(f"{host}: {exc}")
            continue
        records = []
        for element in payload["elements"]:
            tags = element.get("tags", {})
            point = element.get("center", element)
            kind = tags.get("amenity") or tags.get("shop") or tags.get("office") or tags.get("man_made") or ""
            records.append(_record(params, tags.get("name:en") or tags.get("name", ""),
                                   kind.replace("_", " "), tags, point.get("lat"), point.get("lon")))
        return records, []
    return None, problems


def search_live(params):
    """Real businesses from OpenStreetMap, anywhere in the world."""
    city, country = params["city"].strip(), params["country"]
    box = find_city(city, country)
    keyword = re.sub(r"[^\w ]", "", params.get("keyword", "")).strip()

    records, problems = _overpass(params, box, keyword)
    if records is not None:
        return records

    # Backup: the city-search service can also find some businesses (40 at most).
    term = keyword or INDUSTRIES[params["industry"]][1]
    places = _nominatim(q=f"{term} in {city}, {country}", extratags=1,
                        limit=min(params.get("limit", 10), 40))
    records = [
        _record(params, p.get("name", ""), p.get("type", "").replace("_", " "),
                p.get("extratags") or {}, float(p["lat"]), float(p["lon"]))
        for p in places if p.get("addresstype") not in PLACE_TYPES
    ]
    if not records:
        raise RuntimeError("All live servers failed. " + " | ".join(problems))
    # Say so on screen and in the job: these results may be incomplete.
    params["warning"] = "Main live servers failed; partial results from the backup search. " + " | ".join(problems)
    return records


def search_businesses(source, search_parameters):
    """Retrieve business records from the selected source."""
    if source == "Timeout Test":
        raise SearchTimeoutError("Simulated search timeout for testing.")
    if source == "Live":
        return search_live(search_parameters)
    if source != "Fixture":
        raise ValueError(f"Unknown data source: {source}")

    name = "empty" if search_parameters.get("fixture") == "empty" else "sample"
    with (FIXTURE_DIR / f"{name}_businesses.json").open("r", encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("Fixture data must contain a JSON list.")
    return records[:search_parameters.get("limit", 10)]
