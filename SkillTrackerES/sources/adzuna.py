# =============================================================================
# sources/adzuna.py — Adzuna Spain API
#
# Adzuna is the primary source for Spain-based job postings.
# It searches by keyword + city, so results are tightly relevant.
#
# API docs: https://developer.adzuna.com/
# Credentials: free at https://developer.adzuna.com/ — set in .env
#
# Free tier limits: 250 API calls/day.
# With 12 keywords × 5 locations × 3 pages = 180 calls per run, within limits.
# Each page returns up to 50 results, so max ~150 results per keyword/location.
# =============================================================================

import requests
import logging
from config import ADZUNA_APP_ID, ADZUNA_APP_KEY, KEYWORDS, LOCATIONS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

# 'es' is the Adzuna country code for Spain
ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs/es/search"


def _fetch_page(keyword: str, location: str, page: int) -> dict:
    """
    Make a single API call for one keyword + location + page combination.
    Returns the raw JSON response as a dict.
    """
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": 50,  # max allowed by Adzuna free tier
        "what": keyword,
        "where": location,
        "content-type": "application/json",
    }
    resp = requests.get(f"{ADZUNA_BASE}/{page}", params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def _normalize(raw: dict, keyword: str) -> dict:
    """
    Convert a raw Adzuna job dict into our standard internal format.

    Adzuna returns salary as separate min/max fields — we format them
    into a single readable string. The full description is stored in
    'description' for skill extraction; 'description_snippet' is truncated
    for display in the CSV.
    """
    salary_min = raw.get("salary_min")
    salary_max = raw.get("salary_max")
    salary = ""
    if salary_min and salary_max:
        salary = f"€{int(salary_min):,} – €{int(salary_max):,}"
    elif salary_min:
        salary = f"from €{int(salary_min):,}"

    description = raw.get("description", "") or ""
    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company", {}).get("display_name", "").strip(),
        "location": raw.get("location", {}).get("display_name", ""),
        "salary": salary,
        "url": raw.get("redirect_url", "").strip(),
        "posted_date": raw.get("created", "")[:10],
        "source": "Adzuna",
        "description": description.strip(),
        "description_snippet": description[:300].strip(),
        "search_keyword": keyword,
    }


MAX_PAGES = 3  # 3 pages × 50 results = up to 150 per keyword/location combo


def fetch_jobs() -> list[dict]:
    """
    Fetch jobs from Adzuna ES for every keyword + location combination.

    Fetches up to MAX_PAGES pages per combo, stopping early if Adzuna
    signals there are no more results (count field tells us the total
    available, so we don't waste API calls on empty pages).
    If credentials are missing the function logs a warning and returns empty.
    """
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        logger.warning("Adzuna credentials not set — skipping. Set ADZUNA_APP_ID and ADZUNA_APP_KEY in .env")
        return []

    jobs = []
    for keyword in KEYWORDS:
        for location in LOCATIONS:
            try:
                logger.info(f"Adzuna ES: '{keyword}' in '{location}'")
                total_fetched = 0

                for page in range(1, MAX_PAGES + 1):
                    data = _fetch_page(keyword, location, page)
                    results = data.get("results", [])

                    if not results:
                        break  # no more pages available

                    for raw in results:
                        jobs.append(_normalize(raw, keyword))
                    total_fetched += len(results)

                    # If Adzuna returned fewer than 50 results this page,
                    # there are no more pages — no point making another call
                    if len(results) < 50:
                        break

                logger.info(f"  {total_fetched} jobs fetched ({page} page(s))")
            except requests.HTTPError as e:
                logger.error(f"Adzuna error for '{keyword}'/'{location}': {e}")
            except Exception as e:
                logger.error(f"Adzuna unexpected error: {e}")
    return jobs
