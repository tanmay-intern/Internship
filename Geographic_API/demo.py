import requests
from app import load_fixture
from connectors.osm import fetch


def main():
    print("PUNE FIXTURE SAMPLE")
    print(load_fixture("Pune", "restaurant", 3))

    print("\nGOA FIXTURE SAMPLE")
    print(load_fixture("Goa", "restaurant", 2))

    print("\nLIVE API SAMPLE")
    try:
        records = fetch("Pune", "restaurant", 3)
        print(f"Live records returned: {len(records)}")
        for record in records:
            print(record["name"], record["latitude"], record["longitude"])
    except (requests.exceptions.RequestException, RuntimeError) as exc:
        print("Live service is temporarily unavailable:", exc)
        print("No synthetic records are substituted for live data.")


if __name__ == "__main__":
    main()
