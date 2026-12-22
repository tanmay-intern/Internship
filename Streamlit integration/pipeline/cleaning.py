
def clean_businesses(records):
    """
    Clean business records:
    - Remove empty records.
    - Remove duplicate businesses.
    - Standardize text fields.
    - Ignore records without a business name.
    """

    cleaned_records = []
    seen_businesses = set()

    for record in records:
        if not isinstance(record, dict):
            continue

        name = str(record.get("business_name", "")).strip()

        if not name:
            continue

        city = str(record.get("city", "")).strip().title()
        country = str(record.get("country", "")).strip()
        industry = str(record.get("industry", "")).strip().title()
        description = str(record.get("description", "")).strip()
        source = str(record.get("source", "Unknown")).strip()

        # Create a key to identify duplicate businesses.
        unique_key = (name.lower(), city.lower(), country.lower())

        if unique_key in seen_businesses:
            continue

        seen_businesses.add(unique_key)

        cleaned_records.append({
            "business_name": name,
            "city": city,
            "country": country,
            "industry": industry,
            "description": description,
            "source": source,
            "phone": str(record.get("phone", "")).strip(),
            "website": str(record.get("website", "")).strip(),
            "address": str(record.get("address", "")).strip(),
            "latitude": record.get("latitude"),
            "longitude": record.get("longitude")
        })

    return cleaned_records
