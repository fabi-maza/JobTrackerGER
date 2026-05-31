# =============================================================================
# output.py — Saves processed jobs to the SQLite database
#
# The only public function is save(jobs). It:
#   1. Initialises the database (creates tables if first run)
#   2. Filters out jobs already stored (dedup across runs)
#   3. Inserts new jobs into the `jobs` and `job_skills` tables
#
# The `skills_frequency` view in the database is always up-to-date
# automatically — no rebuild step needed.
# =============================================================================

import hashlib
import logging
import re
from datetime import date

import database
from keywords import SKILLS as SKILL_VOCAB

logger = logging.getLogger(__name__)

# Expose the output path so main.py can log it
OUTPUT_DIR = database.OUTPUT_DIR


def _fingerprint(job: dict) -> str:
    """
    Stable hash of title + company used as the primary key (job_id).
    Same logic as pipeline._fingerprint — must stay in sync.
    """
    title = re.sub(r"\s+", " ", job.get("title", "")).strip().lower()
    company = re.sub(r"\s+", " ", job.get("company", "")).strip().lower()
    return hashlib.md5(f"{title}|{company}".encode("utf-8")).hexdigest()


def save(jobs: list[dict]) -> int:
    """
    Save new jobs to the database. Returns the number of rows inserted.

    Jobs already in the database (matched by job_id) are skipped, making
    this safe to call on every run without creating duplicates.
    """
    database.init_db()

    existing_ids = database.get_existing_ids()
    today = date.today().isoformat()

    # Build the flat dicts that database.insert_jobs expects
    new_jobs = []
    for job in jobs:
        job_id = _fingerprint(job)
        if job_id in existing_ids:
            continue

        skills = job.get("skills_found", [])
        new_jobs.append({
            "job_id": job_id,
            "fit_score": job.get("fit_score", 0),
            "date_added": today,
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "location": job.get("location", ""),
            "salary": job.get("salary", ""),
            "source": job.get("source", ""),
            "date_posted": job.get("posted_date", ""),
            "url": job.get("url", ""),
            "search_keyword": job.get("search_keyword", ""),
            "skills_count": len(skills),
            "description": job.get("description_snippet", ""),
            # skills_found and skill_categories are used by database.insert_jobs
            # to populate job_skills — they are not stored in the jobs table
            "skills_found": skills,
            "skill_categories": {skill: SKILL_VOCAB.get(skill, "Other") for skill in skills},
        })

    if not new_jobs:
        logger.info("No new jobs to write.")
        return 0

    database.insert_jobs(new_jobs)
    logger.info(f"Inserted {len(new_jobs)} new jobs into {database.DB_PATH}")
    return len(new_jobs)
