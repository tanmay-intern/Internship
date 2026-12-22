"""Rule-based business industry classification and explainable scoring."""

import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CATEGORY_FILE = BASE_DIR / "config" / "categories.json"

# These weights reproduce the requested output contract: 40 + 30 + 20 + 10 = 100.
DEFAULT_WEIGHTS = {
    "industry": 40,
    "product": 30,
    "geography": 20,
    "contact": 10,
}

def load_categories(path=CATEGORY_FILE):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

def classify_industry(industry_text, categories=None):
    """Return the first matching configured industry, otherwise Unknown."""
    categories = categories if categories is not None else load_categories()
    text = str(industry_text or "").casefold()
    for category, keywords in categories.items():
        for keyword in keywords:
            pattern = r"(?<!\\w)" + re.escape(keyword.casefold()) + r"(?!\\w)"
            if re.search(pattern, text):
                return category
    return "Unknown"

def validate_weights(weights=None):
    weights = DEFAULT_WEIGHTS if weights is None else weights
    if not isinstance(weights, dict):
        raise ValueError("Weights must be supplied as a dictionary.")
    if set(weights) != set(DEFAULT_WEIGHTS):
        raise ValueError("Weights must contain exactly: industry, product, geography, contact.")
    for component, value in weights.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"Weight for {component} must be a non-negative number.")
    if sum(weights.values()) != 100:
        raise ValueError("Scoring weights must total exactly 100.")
    return dict(weights)

def score_business(record, weights=None, categories=None):
    weights = validate_weights(weights)
    industry = classify_industry(record.get("industry_text", ""), categories)
    raw_product_service = str(record.get("product_service", "")).strip().casefold()
    product_service = {
        "product": "Product",
        "service": "Service",
        "both": "Both"
        }.get(raw_product_service, "Unknown")
    
    # Unknown industries receive neither industry nor product points.
    checks = {
        "industry": industry != "Unknown",
        "product": industry != "Unknown" and product_service != "Unknown",
        "geography": bool(record.get("geography_matched", False)),
        "contact": bool(str(record.get("contact", "")).strip()),
    }
    reason_text = {
        "industry": ("Industry identified" if checks["industry"] else "Industry not identified"),
        "product": ("Product/Service identified" if checks["product"] else "Product/Service not identified"),
        "geography": ("Geography matched" if checks["geography"] else "Geography not matched"),
        "contact": ("Contact available" if checks["contact"] else "Contact not available"),
    }
    reasons = {
        component: {
            "reason": reason_text[component],
            "points": weights[component] if checks[component] else 0,
        }
        for component in weights
    }
    score = sum(item["points"] for item in reasons.values())
    return {
        "business_name": record.get("business_name", "Unnamed Business"),
        "industry": industry,
        "product_service": product_service if industry != "Unknown" else "Unknown",
        "score": score,
        "component_reasons": reasons,
    }

def get_lead_priority(score):
    if score >= 85:
        return "High-Priority Lead"
    elif score >= 70:
        return "Priority Lead"
    elif score >= 50:
        return "Potential Lead"
    elif score >= 25:
        return "Low-Priority Prospect"
    else:
        return "Unmatched Business"


def get_lead_assessment(score):
    return "PASS" if score >= 50 else "FAIL"
