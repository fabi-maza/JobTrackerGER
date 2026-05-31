# =============================================================================
# sources/remotive.py — Remotive remote jobs API
#
# Remotive is a remote-only job board. Since fully remote jobs can be done
# from Spain, no location filter is applied — all matching remote jobs are
# included regardless of where the company is based.
#
# API docs: https://remotive.com/api/remote-jobs (no key required)
#
# The API's keyword search is unreliable (returns loosely related jobs), so
# instead we fetch jobs by category and filter locally by title. Only jobs
# whose title contains all words from at least one of our target keywords
# are kept — e.g. "data engineer" requires both "data" and "engineer" in
# the title, which filters out off-target roles like "video editor".
# =============================================================================

import requests
import logging
from config import KEYWORDS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

REMOTIVE_BASE = "https://remotive.com/api/remote-jobs"

# Categories that cover our target roles.
# Fetching by category gives a broader pool than keyword search,
# which Remotive's API handles poorly for technical terms.
_CATEGORIES = ["data", "software-dev", "devops-sysadmin"]


def _title_matches_any_keyword(job: dict) -> bool:
    """
    Return True if the job title contains all words from at least one keyword.

    Example: keyword "data engineer" → title must contain both "data" AND "engineer".
    This is intentionally strict to avoid off-topic roles (copywriters,
    video editors, etc.) that Remotive's broad category search returns.
    """
    title = job.get("title", "").lower()
    for keyword in KEYWORDS:
        if all(word in title for word in keyword.lower().split()):
            return True
    return False


def _normalize(raw: dict) -> dict:
    """Convert a raw Remotive job dict into our standard internal format."""
    description = raw.get("description", "") or ""

    # Find which of our keywords first matched this job's title,
    # so the search_keyword field is populated consistently with Adzuna
    title = raw.get("title", "").lower()
    matched_keyword = next(
        (kw for kw in KEYWORDS if all(w in title for w in kw.lower().split())),
        "remotive"
    )
    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company_name", "").strip(),
        "location": raw.get("candidate_required_location", "Remote").strip(),
        "salary": (raw.get("salary", "") or "").strip(),
        "url": raw.get("url", "").strip(),
        "posted_date": (raw.get("publication_date") or "")[:10],
        "source": "Remotive",
        "description": description.strip(),
        "description_snippet": description[:300].strip(),
        "search_keyword": matched_keyword,
    }


def fetch_jobs() -> list[dict]:
    """
    Fetch jobs from target categories and return those with matching titles.

    A seen_ids set prevents the same job from being added twice if it appears
    in multiple categories (e.g. a data engineering role in both 'data' and
    'software-dev').
    """
    all_raw: list[dict] = []
    seen_ids: set = set()

    for category in _CATEGORIES:
        try:
            logger.info(f"Remotive: fetching category '{category}'")
            resp = requests.get(
                REMOTIVE_BASE,
                params={"category": category, "limit": 200},
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            results = resp.json().get("jobs", [])
            for r in results:
                rid = r.get("id")
                if rid not in seen_ids:
                    seen_ids.add(rid)
                    all_raw.append(r)
            logger.info(f"  {len(results)} jobs fetched")
        except requests.HTTPError as e:
            logger.error(f"Remotive error for '{category}': {e}")
        except Exception as e:
            logger.error(f"Remotive unexpected error: {e}")

    matched = [r for r in all_raw if _title_matches_any_keyword(r)]
    logger.info(f"Remotive: {len(matched)}/{len(all_raw)} jobs matched target titles")
    return [_normalize(r) for r in matched]
