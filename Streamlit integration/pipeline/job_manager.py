
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def create_job(search_parameters):
    """Create a new search job with a unique ID."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"

    job = {
        "job_id": job_id,
        "status": "created",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "search_parameters": search_parameters,
        "total_found": 0,
        "accepted": 0,
        "rejected": 0,
        "error": None
    }

    save_job(job)
    return job


def save_job(job):
    """Persist job information as JSON."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    job_file = OUTPUT_DIR / f"{job['job_id']}.json"

    with job_file.open("w", encoding="utf-8") as file:
        json.dump(job, file, indent=4, ensure_ascii=False)


def update_job(job, **updates):
    """Update job information and persist the changes."""

    job.update(updates)
    save_job(job)
    return job
