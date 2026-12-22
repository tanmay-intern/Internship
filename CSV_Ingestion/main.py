
from pathlib import Path

from connectors.csv_import import import_csv
from connectors.source_permissions import (
    is_provider_enabled
)


BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "fixtures" / "sample_suppliers.csv"
PERMISSIONS_FILE = BASE_DIR / "source_permissions.csv"


def run_workflow():

    print("\nDAY 04 - CSV INGESTION WORKFLOW")
    print("--------------------------------")

    # Step 1: Check provider permission
    provider = "Manual CSV"

    if not is_provider_enabled(provider, PERMISSIONS_FILE):
        print(f"BLOCKED: {provider} is not approved.")
        return

    print(f"Permission verified: {provider}")

    # Step 2: Import CSV records
    try:
        accepted, rejected = import_csv(CSV_FILE)

    except (ValueError, FileNotFoundError) as error:
        print(f"Import failed: {error}")
        return

    # Step 3: Display results
    print("\nIMPORT SUMMARY")
    print(f"Accepted records: {len(accepted)}")
    print(f"Rejected records: {len(rejected)}")

    print("\nACCEPTED RECORDS")
    for record in accepted:
        print(record)

    print("\nREJECTED RECORDS")
    for record in rejected:
        print(record)

    print("\nWorkflow completed successfully.")


if __name__ == "__main__":
    run_workflow()
