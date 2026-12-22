
from connectors.search_connector import (
    search_businesses,
    find_city,
    CityNotFoundError,
    SearchTimeoutError
)

from pipeline.validation import validate_search
from pipeline.cleaning import clean_businesses
from pipeline.scoring import score_businesses
from pipeline.job_manager import create_job, update_job


def run_search(search_parameters):
    """Run the complete business search pipeline."""

    is_valid, error = validate_search(
        country=search_parameters.get("country"),
        city=search_parameters.get("city"),
        industry=search_parameters.get("industry"),
        keyword=search_parameters.get("keyword", ""),
        source=search_parameters.get("source"),
        limit=search_parameters.get("limit")
    )

    # Invalid inputs must not create a job.
    if not is_valid:
        return {
            "success": False,
            "error": error,
            "job": None,
            "results": []
        }

    # An unsupported city is invalid input, so check it before creating a job.
    if search_parameters["source"] == "Live":
        try:
            find_city(search_parameters["city"].strip(), search_parameters["country"])
        except CityNotFoundError as exc:
            return {"success": False, "error": str(exc), "job": None, "results": []}
        except Exception:
            pass  # lookup is down: the job below retries and records the failure

    job = create_job(search_parameters)

    try:
        update_job(job, status="running")

        raw_records = search_businesses(
            search_parameters["source"],
            search_parameters
        )

        # Keep only records matching the selected search.
        matching_records = [
            record for record in raw_records
            if record.get("city", "").casefold()
            == search_parameters["city"].casefold()
            and record.get("country", "").casefold()
            == search_parameters["country"].casefold()
            and record.get("industry", "").casefold()
            == search_parameters["industry"].casefold()
        ]

        keyword = search_parameters.get("keyword", "").strip().casefold()

        if keyword:
            matching_records = [
                record for record in matching_records
                if keyword in (
                    record.get("business_name", "") + " "
                    + record.get("description", "")
                ).casefold()
            ]

        cleaned_records = clean_businesses(matching_records)
        scored_records = score_businesses(cleaned_records)

        update_job(
            job,
            status="completed",
            total_found=len(raw_records),
            accepted=len(scored_records),
            rejected=len(raw_records) - len(scored_records),
            results=scored_records,
            warning=search_parameters.get("warning"),
            error=None
        )

        return {
            "success": True,
            "error": None,
            "job": job,
            "results": scored_records
        }

    except SearchTimeoutError as exc:
        update_job(
            job,
            status="failed",
            error=str(exc)
        )

        return {
            "success": False,
            "error": str(exc),
            "job": job,
            "results": []
        }

    except Exception as exc:
        update_job(
            job,
            status="failed",
            error=str(exc)
        )

        return {
            "success": False,
            "error": str(exc),
            "job": job,
            "results": []
        }
