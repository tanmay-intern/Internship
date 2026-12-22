
import csv


def is_provider_enabled(provider, permissions_file="source_permissions.csv"):
    with open(permissions_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("Permissions file has no headers.")

        required_fields = ["provider", "decision"]

        if not all(field in reader.fieldnames for field in required_fields):
            raise ValueError("Permissions file is missing required headers.")

        matches = []

        for row in reader:
            cleaned = {
                key.strip(): value.strip() if value else ""
                for key, value in row.items()
                if key is not None
            }

            if cleaned.get("provider", "").lower() == provider.strip().lower():
                matches.append(cleaned)

        # Fail closed if provider is missing or duplicated
        if len(matches) != 1:
            return False

    permission = matches[0]

    return (
       permission.get("decision", "").upper() == "ENABLED"
       and permission.get("approver", "").strip().lower() not in ("", "pending")
       and permission.get("access", "").strip().lower() != "not approved"
)



def execute_provider(provider):
    if not is_provider_enabled(provider):
        print(f"BLOCKED: {provider} is not approved.")
        return False

    print(f"ALLOWED: {provider} passed the permission check.")
    return True


if __name__ == "__main__":
    execute_provider("Google Places")
    execute_provider("LinkedIn")
    execute_provider("IndiaMART")
    execute_provider("Manual CSV")
