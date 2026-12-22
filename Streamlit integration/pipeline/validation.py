import pycountry

from connectors.search_connector import INDUSTRIES

# Every country in the world, with India first.
COUNTRIES = ["India"] + sorted(
    name for name in (getattr(c, "common_name", c.name) for c in pycountry.countries) if name != "India"
)
SUPPORTED_INDUSTRIES = list(INDUSTRIES)
SUPPORTED_SOURCES = ["Fixture", "Live", "Timeout Test"]


def validate_search(country, city, industry, keyword, source, limit):
    """Validate search inputs and return (is_valid, error_message)."""
    if country not in COUNTRIES:
        return False, "Please select a country."
    if not city or not city.strip():
        return False, "Please enter a city."
    if industry not in SUPPORTED_INDUSTRIES:
        return False, "Please select an industry."
    if source not in SUPPORTED_SOURCES:
        return False, "Please select a valid source."
    if not isinstance(limit, int) or isinstance(limit, bool):
        return False, "Limit must be a whole number."
    if limit < 1 or limit > 100:
        return False, "Limit must be between 1 and 100."
    return True, ""
