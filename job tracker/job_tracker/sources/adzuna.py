# =============================================================================
# sources/adzuna.py — Adzuna API (free tier, Germany market)
# =============================================================================

import requests
import logging
from config import ADZUNA_APP_ID, ADZUNA_APP_KEY, KEYWORDS, LOCATIONS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs/de/search"

# _fetch_page hace la llamada a la API, _normalize convierte el resultado al formato estándar,
# fetch_jobs orquesta todo: itera por keyword y ciudad, llama a las dos anteriores y devuelve una lista única.


# Sends a single search request to the Adzuna API with the given keyword,
# location, and page number. Returns the raw JSON response as a dictionary.
def _fetch_page(keyword: str, location: str, page: int) -> dict:
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": 50,
        "what": keyword,
        "where": location,
        "content-type": "application/json",
    }
    url = f"{ADZUNA_BASE}/{page}"
    resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()

# Converts a single raw Adzuna job (as returned by the API) into our
# standard format and formats salary (if available)
def _normalize(raw: dict, keyword: str) -> dict:
    location_parts = raw.get("location", {}).get("display_name", "")
    salary_min = raw.get("salary_min")
    salary_max = raw.get("salary_max")
    salary = ""
    if salary_min and salary_max:
        salary = f"€{int(salary_min):,} – €{int(salary_max):,}"
    elif salary_min:
        salary = f"from €{int(salary_min):,}"

    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company", {}).get("display_name", "").strip(),
        "location": location_parts,
        "salary": salary,
        "url": raw.get("redirect_url", "").strip(),
        "posted_date": raw.get("created", "")[:10],
        "source": "Adzuna",
        "description_snippet": raw.get("description", "")[:300].strip(),
        "search_keyword": keyword,
    }

# Loops through every combination of keyword and location from config, fetches page 1 of results for each,
# normalizes every job, using the previously defined function and returns them all as a list.
def fetch_jobs() -> list[dict]:
    """Fetch jobs from Adzuna DE for all configured keywords and locations."""
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        logger.warning("Adzuna API credentials not set — skipping. Set ADZUNA_APP_ID and ADZUNA_APP_KEY environment variables.")
        return []

    jobs = []
    for keyword in KEYWORDS:
        for location in LOCATIONS:
            try:
                logger.info(f"Adzuna: searching '{keyword}' in '{location}'")
                data = _fetch_page(keyword, location, page=1)
                results = data.get("results", [])
                for raw in results:
                    jobs.append(_normalize(raw, keyword))
                logger.info(f"  → {len(results)} jobs found")
            except requests.HTTPError as e:
                logger.error(f"Adzuna HTTP error for '{keyword}'/'{location}': {e}")
            except Exception as e:
                logger.error(f"Adzuna unexpected error: {e}")
    return jobs