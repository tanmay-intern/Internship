
from flask import Flask, render_template, request, jsonify, send_file
from scoring import (
    score_business,
    get_lead_priority,
    get_lead_assessment
)
import pandas as pd
from io import BytesIO
import csv

app = Flask(__name__)

# Maximum upload size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Supported CSV columns
SUPPORTED_COLUMNS = {
    "business_name",
    "industry_text",
    "product_service",
    "location",
    "geography_matched",
    "contact"
}


@app.route("/")
def home():
    return render_template("index.html")


def parse_geography(value):
    """Convert common CSV values into a Boolean."""
    value = str(value or "").strip().casefold()

    return value in ("yes", "true", "1", "y")


def clean_value(value):
    """Convert missing CSV values into empty strings."""
    if pd.isna(value):
        return ""
    return str(value).strip()


@app.route("/api/score", methods=["POST"])
def calculate_score():
    data = request.get_json(silent=True) or {}

    product_service = str(
        data.get("product_service") or ""
    ).strip().lower()

    if product_service not in ("product", "service", "both"):
        product_service = ""

    record = {
        "business_name": str(
            data.get("business_name") or "Unnamed Business"
        ).strip() or "Unnamed Business",

        "industry_text": str(
            data.get("industry_text") or ""
        ).strip(),

        "product_service": product_service,

        "geography_matched": (
            data.get("geography_matched") is True
        ),

        "contact": str(data.get("contact") or "").strip()
    }

    try:
        result = score_business(record)

        result["lead_assessment"] = get_lead_assessment(
            result["score"]
        )
        result["lead_priority"] = get_lead_priority(
            result["score"]
        )
        result["location"] = str(
            data.get("location") or ""
        ).strip()

        return jsonify(result)

    except Exception:
        app.logger.exception("Individual scoring failed")
        return jsonify({
            "error": "An internal scoring error occurred."
        }), 500


@app.route("/sample-csv")
def download_sample_csv():
    """Download a sample CSV template."""

    sample_data = [
        {
            "business_name": "City Electronics",
            "industry_text": "Retail electronics shop",
            "product_service": "Both",
            "location": "Panjim, Goa",
            "geography_matched": "Yes",
            "contact": "9876543210"
        },
        {
            "business_name": "Greenfield Agro Machines",
            "industry_text": "Manufacturing agricultural machines",
            "product_service": "Product",
            "location": "Pune",
            "geography_matched": "Yes",
            "contact": ""
        },
        {
            "business_name": "BrightPath Learning Centre",
            "industry_text": "Education and training",
            "product_service": "Service",
            "location": "Mumbai",
            "geography_matched": "No",
            "contact": "info@example.com"
        },
        {
            "business_name": "Local Business",
            "industry_text": "",
            "product_service": "",
            "location": "",
            "geography_matched": "",
            "contact": ""
        }
    ]

    output = BytesIO()

    df = pd.DataFrame(sample_data)
    output.write(df.to_csv(index=False).encode("utf-8-sig"))
    output.seek(0)

    return send_file(
        output,
        mimetype="text/csv",
        as_attachment=True,
        download_name="leadlens_sample.csv"
    )


@app.route("/api/score-csv", methods=["POST"])
def calculate_csv_score():

    if "file" not in request.files:
        return jsonify({
            "error": "Please select a CSV file."
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "error": "No file selected."
        }), 400

    if not file.filename.lower().endswith(".csv"):
        return jsonify({
            "error": "Only CSV files are supported."
        }), 400

    try:
        df = pd.read_csv(
            file,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

        # Normalize column names
        df.columns = [
            str(column).strip().lower()
            for column in df.columns
        ]

        if df.empty:
            return jsonify({
                "error": "The CSV file contains no business records."
            }), 400

        if not any(column in SUPPORTED_COLUMNS for column in df.columns):
            return jsonify({
                "error": "No supported columns found. Please use the sample CSV template."
            }), 400

        results = []

        for index, row in df.iterrows():

            record = {
                "business_name": (
                    clean_value(row.get("business_name", ""))
                    or f"Business {index + 1}"
                ),

                "industry_text": clean_value(
                    row.get("industry_text", "")
                ),

                "product_service": clean_value(
                    row.get("product_service", "")
                ).lower(),

                "geography_matched": parse_geography(
                    row.get("geography_matched", "")
                ),

                "contact": clean_value(
                    row.get("contact", "")
                )
            }

            if record["product_service"] not in (
                "product", "service", "both"
            ):
                record["product_service"] = ""

            result = score_business(record)

            result["lead_assessment"] = get_lead_assessment(
                result["score"]
            )

            result["lead_priority"] = get_lead_priority(
                result["score"]
            )

            result["location"] = clean_value(
                row.get("location", "")
            )

            result["row_number"] = index + 2

            results.append(result)

        total = len(results)
        passed = sum(
            1 for item in results
            if item["lead_assessment"] == "PASS"
        )

        failed = total - passed

        average_score = round(
            sum(item["score"] for item in results) / total,
            2
        )

        summary = {
            "total_businesses": total,
            "passed": passed,
            "failed": failed,
            "average_score": average_score
        }

        return jsonify({
            "summary": summary,
            "results": results
        })

    except pd.errors.EmptyDataError:
        return jsonify({
            "error": "The uploaded CSV file is empty."
        }), 400

    except UnicodeDecodeError:
        return jsonify({
            "error": "Unable to read the CSV encoding. Save the file as UTF-8 CSV and try again."
        }), 400

    except Exception:
        app.logger.exception("CSV scoring failed")
        return jsonify({
            "error": "Unable to process this CSV file."
        }), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "File is too large. Maximum upload size is 5 MB."
    }), 413


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
