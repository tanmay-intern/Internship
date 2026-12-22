
POINTS = [
    ("business_name", 20, "Name"),
    ("latitude", 20, "Map location"),
    ("address", 20, "Address"),
    ("phone", 20, "Phone"),
    ("website", 20, "Website"),
]


def score_businesses(records):
    """
    Score how complete each record is (maximum 100) and put the best first.
    City, country and industry come from the search, so they earn no points.
    """
    scored_records = []
    for record in records:
        found = [(points, label) for field, points, label in POINTS
                 if record.get(field) not in (None, "")]
        scored_record = record.copy()
        scored_record["score"] = sum(points for points, _ in found)
        scored_record["score_reasons"] = [f"{label} available" for _, label in found]
        scored_records.append(scored_record)
    return sorted(scored_records, key=lambda r: r["score"], reverse=True)
