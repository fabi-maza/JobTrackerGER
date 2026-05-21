# =============================================================================
# pipeline.py — Deduplication, filtering, and normalization
# =============================================================================

import hashlib
import logging
import re
from config import EXCLUDE_KEYWORDS, MIN_SALARY_EUR

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Fingerprinting & deduplication
# ---------------------------------------------------------------------------

def _fingerprint(job: dict) -> str:
    """Create a stable hash from title + company (case-insensitive)."""
    title = re.sub(r"\s+", " ", job.get("title", "")).strip().lower()
    company = re.sub(r"\s+", " ", job.get("company", "")).strip().lower()
    key = f"{title}|{company}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()


def deduplicate(jobs: list[dict]) -> list[dict]:
    """Remove duplicate jobs (same title + company across sources)."""
    seen = {}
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


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

def _extract_salary_value(salary_str: str) -> float | None:
    """Try to extract a numeric annual salary from a string."""
    if not salary_str:
        return None
    # Remove currency symbols and spaces
    cleaned = salary_str.replace("€", "").replace(",", "").replace(".", "").strip()
    numbers = re.findall(r"\d+", cleaned)
    if not numbers:
        return None
    # Take the first (minimum) number
    val = float(numbers[0])
    # If it looks like it's in thousands (e.g. "60k"), multiply
    if "k" in salary_str.lower():
        val *= 1000
    # Rough heuristic: if value is small (< 1000), assume it's monthly → annualise
    if val < 1000:
        val *= 12
    return val


def _contains_excluded_keyword(job: dict) -> bool:
    """Return True if the job should be excluded based on EXCLUDE_KEYWORDS."""
    text = " ".join([
        job.get("title", ""),
        job.get("description_snippet", ""),
    ]).lower()
    return any(kw.lower() in text for kw in EXCLUDE_KEYWORDS)


def filter_jobs(jobs: list[dict]) -> list[dict]:
    """Apply keyword exclusion and optional salary filter."""
    filtered = []
    excluded_kw = 0
    excluded_salary = 0

    for job in jobs:
        if _contains_excluded_keyword(job):
            excluded_kw += 1
            continue
        if MIN_SALARY_EUR > 0:
            salary_val = _extract_salary_value(job.get("salary", ""))
            if salary_val is not None and salary_val < MIN_SALARY_EUR:
                excluded_salary += 1
                continue
        filtered.append(job)

    if excluded_kw:
        logger.info(f"Filter: removed {excluded_kw} jobs with excluded keywords")
    if excluded_salary:
        logger.info(f"Filter: removed {excluded_salary} jobs below salary threshold")
    return filtered


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------

def normalize(jobs: list[dict]) -> list[dict]:
    """Ensure every job dict has all expected fields."""
    fields = ["title", "company", "location", "salary", "url",
              "posted_date", "source", "description_snippet", "search_keyword"]
    normalized = []
    for job in jobs:
        clean = {f: str(job.get(f, "") or "").strip() for f in fields}
        normalized.append(clean)
    return normalized


# ---------------------------------------------------------------------------
# Combined pipeline
# ---------------------------------------------------------------------------

def run(jobs: list[dict]) -> list[dict]:
    jobs = normalize(jobs)
    jobs = deduplicate(jobs)
    jobs = filter_jobs(jobs)
    return jobs
