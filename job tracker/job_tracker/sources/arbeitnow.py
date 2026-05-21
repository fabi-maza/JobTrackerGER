# =============================================================================
# sources/arbeitnow.py — Arbeitnow job board API (free, no key required)
# Docs: https://www.arbeitnow.com/blog/job-board-api
# Focuses on Europe / remote jobs, strong Germany coverage
# =============================================================================

import requests
import logging
from config import KEYWORDS, EXCLUDE_KEYWORDS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

BASE_URL = "https://www.arbeitnow.com/api/job-board-api"
MAX_PAGES = 3  # 100 results per page, 3 pages = up to 300 jobs


def _matches_keyword(job: dict, keyword: str) -> bool:
    """Check if a job is relevant to the given keyword."""
    text = " ".join([
        job.get("title", ""),
        job.get("description", ""),
        " ".join(job.get("tags", [])),
    ]).lower()
    return keyword.lower() in text


def _normalize(raw: dict, keyword: str) -> dict:
    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company_name", "").strip(),
        "location": raw.get("location", "").strip(),
        "salary": "",  # not provided by this API
        "url": raw.get("url", "").strip(),
        "posted_date": str(raw.get("created_at", ""))[:10],
        "source": "Arbeitnow",
        "description_snippet": raw.get("description", "")[:300].strip(),
        "search_keyword": keyword,
    }


def fetch_jobs() -> list[dict]:
    """Fetch jobs from Arbeitnow API and filter by configured keywords."""
    all_jobs = []

    try:
        # Fetch up to MAX_PAGES pages
        for page in range(1, MAX_PAGES + 1):
            logger.info(f"Arbeitnow: fetching page {page}/{MAX_PAGES}")
            resp = requests.get(BASE_URL, params={"page": page}, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            results = data.get("data", [])

            if not results:
                logger.info("Arbeitnow: no more results")
                break

            all_jobs.extend(results)
            logger.info(f"  → {len(results)} jobs fetched")

    except requests.HTTPError as e:
        logger.error(f"Arbeitnow HTTP error: {e}")
    except Exception as e:
        logger.error(f"Arbeitnow unexpected error: {e}")

    # Filter by keywords locally since the API has no keyword search param
    matched = []
    for keyword in KEYWORDS:
        for job in all_jobs:
            if _matches_keyword(job, keyword):
                matched.append(_normalize(job, keyword))

    logger.info(f"Arbeitnow: {len(matched)} jobs matched after keyword filtering")
    return matched