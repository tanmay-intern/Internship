
import csv


# Mandatory columns required in every CSV file
REQUIRED_FIELDS = [
    "name",
    "country",
    "city",
    "industry",
    "source_ref"
]


def import_csv(file_path):
    accepted_rows = []
    rejected_rows = []

    try:
        with open(file_path, "r", newline="", encoding="utf-8-sig") as csv_file:

            # Read CSV using column headers as dictionary keys
            reader = csv.DictReader(csv_file)

            # Check whether the required headers exist
            if reader.fieldnames is None:
                raise ValueError("CSV file is empty or has no header.")

            headers = [
                header.strip() if header else ""
                for header in reader.fieldnames
            ]

            missing_headers = [
                field for field in REQUIRED_FIELDS
                if field not in headers
            ]

            if missing_headers:
                raise ValueError(
                    f"Missing required headers: {missing_headers}"
                )

            # Process each CSV row
            for row_number, row in enumerate(reader, start=2):

                # Trim spaces from column names and values
                cleaned_row = {
                    key.strip(): value.strip() if value else ""
                    for key, value in row.items()
                    if key is not None
                }

                # Check mandatory values
                missing_values = [
                    field for field in REQUIRED_FIELDS
                    if not cleaned_row.get(field)
                ]

                if missing_values:
                    rejected_rows.append({
                        "row_number": row_number,
                        "reason": f"Missing values: {missing_values}"
                    })
                else:
                    accepted_rows.append(cleaned_row)

    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    return accepted_rows, rejected_rows


if __name__ == "__main__":
    file_path = "fixtures/sample_suppliers.csv"

    try:
        accepted, rejected = import_csv(file_path)

        print("\nCSV IMPORT RESULTS")
        print("-"*4*5)
        print(f"Accepted records: {len(accepted)}")
        print(f"Rejected records: {len(rejected)}")

        print("\nAccepted Records:")
        for record in accepted:
            print(record)

        print("\nRejected Records:")
        for record in rejected:
            print(record)

    except ValueError as error:
        print(f"Import failed: {error}")

    except FileNotFoundError as error:
        print(f"Import failed: {error}")
