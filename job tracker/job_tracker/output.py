# =============================================================================
# output.py — CSV writer with incremental append and dedup against existing
# =============================================================================

import csv
import os
import logging
from datetime import date
from config import OUTPUT_CSV

logger = logging.getLogger(__name__)

FIELDS = ["fit_score", "date_added", "title", "company", "location",
          "salary", "source", "posted_date", "url", "search_keyword",
          "description_snippet"]


def _load_existing_urls(path: str) -> set:
    """Read URLs already in the CSV to avoid re-adding jobs across runs."""
    if not os.path.exists(path):
        return set()
    seen = set()
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("url"):
                    seen.add(row["url"].strip())
    except Exception as e:
        logger.warning(f"Could not read existing CSV: {e}")
    return seen


def save(jobs: list[dict], path: str = OUTPUT_CSV) -> int:
    """
    Append new jobs to the CSV file.
    Returns the number of new rows written.
    """
    existing_urls = _load_existing_urls(path)
    new_jobs = [j for j in jobs if j.get("url") and j["url"] not in existing_urls]

    if not new_jobs:
        logger.info("No new jobs to write — CSV is already up to date.")
        return 0

    file_exists = os.path.exists(path)
    today = date.today().isoformat()

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        if not file_exists:
            writer.writeheader()
        for job in new_jobs:
            job["date_added"] = today
            writer.writerow({k: job.get(k, "") for k in FIELDS})

    logger.info(f"Wrote {len(new_jobs)} new jobs to {path}")
    return len(new_jobs)
