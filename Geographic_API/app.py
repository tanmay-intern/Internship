
import json
from pathlib import Path

from connectors.osm import fetch


BASE_DIR = Path(__file__).resolve().parent
FIXTURE_DIR = BASE_DIR / "fixtures"

CITIES = ["pune", "goa"]
CATEGORIES = ["restaurant", "hospital", "school", "hotel", "cafe"]


def load_fixture(city, category, limit):

    files = {
        "pune": "pune.json",
        "goa": "goa.json"
    }

    city = city.strip().lower()
    category = category.strip().lower()
    file_path = FIXTURE_DIR / files[city]

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    records = [
        r for r in data.get("records", [])
        if r.get("category", "").lower() == category
    ]

    return records[:limit]


def display_records(records):

    if not records:
        print("\nNo records found.")
        return

    print(f"\nTotal records: {len(records)}")

    for r in records:
        print("\n-------------------------")
        print("Name:", r.get("name", "Unknown"))
        print("Category:", r.get("category", "Unknown"))
        print("ID:", r.get("source_id", r.get("test_id", "N/A")))
        print("Latitude:", r.get("latitude", "N/A"))
        print("Longitude:", r.get("longitude", "N/A"))


def main():

    print("\n====================================")
    print("      GEOGRAPHIC API DISCOVERY")
    print("====================================")

    try:
        city = input("Enter any Indian city, district, or locality: ").strip().lower()

        category = input(
            "Enter category (restaurant/hospital/school/hotel/cafe): "
        ).strip().lower()

        if category not in CATEGORIES:
            raise ValueError("Invalid category.")

        limit = int(input("Enter record limit: "))

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        mode = input("Select mode (fixture/live): ").strip().lower()

        if mode == "fixture":
            if city not in CITIES:
                raise ValueError("Fixture Mode contains sample data only for Pune and Goa. Use Live Mode for other Indian locations.")
            records = load_fixture(city, category, limit)
            print("\nFIXTURE MODE - Synthetic test data")

        elif mode == "live":

            print("\nConnecting to OpenStreetMap...")

            dietary_preference = input("Food preference (any/vegetarian/non_vegetarian; restaurants/cafes only): ").strip().lower() or "any"
            records = fetch(city, category, limit, dietary_preference)

            print("\nLIVE MODE - OpenStreetMap")

        else:
            raise ValueError("Choose fixture or live.")

        display_records(records)

        if mode == "live" and records:
            print("\n© OpenStreetMap contributors")
            print("Licence: https://www.openstreetmap.org/copyright")

    except (ValueError, RuntimeError, OSError) as error:
        print("\nJob failed:", error)


if __name__ == "__main__":
    main()
