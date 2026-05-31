# =============================================================================
# pipeline.py — Normalization, deduplication, and filtering
#
# Takes the raw list of jobs collected from all sources and returns a clean
# list ready for scoring and skill extraction.
#
# Steps (in order):
#   1. normalize  — ensure all fields exist, strip HTML from text
#   2. deduplicate — remove jobs seen from multiple sources
#   3. filter     — drop jobs matching EXCLUDE_KEYWORDS
# =============================================================================

import hashlib
import logging
import re
from config import EXCLUDE_KEYWORDS, MIN_SALARY_EUR

logger = logging.getLogger(__name__)

# Used to strip HTML tags left in descriptions by Adzuna / Remotive
_HTML_TAG = re.compile(r"<[^>]+>")


def _fingerprint(job: dict) -> str:
    """
    Create a stable identifier from title + company (lowercased, whitespace-normalised).

    Used for deduplication — the same job appearing on Adzuna and Remotive
    will produce the same fingerprint and be counted only once.
    MD5 is fine here since this is not a security use case.
    """
    title = re.sub(r"\s+", " ", job.get("title", "")).strip().lower()
    company = re.sub(r"\s+", " ", job.get("company", "")).strip().lower()
    return hashlib.md5(f"{title}|{company}".encode("utf-8")).hexdigest()


def deduplicate(jobs: list[dict]) -> list[dict]:
    """
    Remove jobs with the same title + company fingerprint.

    The first occurrence (from the first source in main.py) is kept.
    This matters because Adzuna tends to have richer descriptions than Remotive,
    so Adzuna is listed first in main.py.
    """
    seen: dict[str, bool] = {}
    unique = []
    for job in jobs:
        fp = _fingerprint(job)
        if fp not in seen:
            seen[fp] = True
            unique.append(job)
    removed = len(jobs) - len(unique)
    if removed:
        logger.info(f"Deduplication: removed {removed} duplicates, {len(unique)} remaining")
    return unique


def _contains_excluded(job: dict) -> bool:
    """Return True if the job title or description contains an excluded keyword."""
    text = " ".join([job.get("title", ""), job.get("description_snippet", "")]).lower()
    return any(kw.lower() in text for kw in EXCLUDE_KEYWORDS)


def filter_jobs(jobs: list[dict]) -> list[dict]:
    """Drop jobs that match any keyword in EXCLUDE_KEYWORDS (config.py)."""
    filtered = [j for j in jobs if not _contains_excluded(j)]
    removed = len(jobs) - len(filtered)
    if removed:
        logger.info(f"Filter: removed {removed} jobs with excluded keywords")
    return filtered


def normalize(jobs: list[dict]) -> list[dict]:
    """
    Ensure every job dict has exactly the expected fields, all as strings.

    Also strips HTML from description fields here so that both the scorer
    (which uses description_snippet) and the extractor (which uses description)
    always receive plain text — regardless of which source produced the job.
    """
    fields = ["title", "company", "location", "salary", "url",
              "posted_date", "source", "description", "description_snippet", "search_keyword"]
    result = []
    for job in jobs:
        clean = {f: str(job.get(f, "") or "").strip() for f in fields}
        clean["description"] = _HTML_TAG.sub(" ", clean["description"]).strip()
        clean["description_snippet"] = _HTML_TAG.sub(" ", clean["description_snippet"])[:300].strip()
        result.append(clean)
    return result


def run(jobs: list[dict]) -> list[dict]:
    """Run the full pipeline: normalize → deduplicate → filter."""
    jobs = normalize(jobs)
    jobs = deduplicate(jobs)
    jobs = filter_jobs(jobs)
    return jobs
