import requests
import logging
from config import KEYWORDS, EXCLUDE_KEYWORDS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

BASE_URL = "https://www.arbeitnow.com/api/job-board-api"
MAX_PAGES = 3

_SPAIN_SIGNALS = ["spain", "españa", "barcelona", "madrid", "valencia", "sevilla", "remote", ""]


def _is_spain_relevant(job: dict) -> bool:
    location = (job.get("location") or "").lower()
    if not location or "remote" in location:
        return True
    return any(signal in location for signal in _SPAIN_SIGNALS if signal)


def _matches_keyword(job: dict, keyword: str) -> bool:
    text = " ".join([
        job.get("title", ""),
        job.get("description", ""),
        " ".join(job.get("tags", [])),
    ]).lower()
    return keyword.lower() in text


def _normalize(raw: dict, keyword: str) -> dict:
    description = raw.get("description", "") or ""
    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company_name", "").strip(),
        "location": raw.get("location", "").strip(),
        "salary": "",
        "url": raw.get("url", "").strip(),
        "posted_date": str(raw.get("created_at", ""))[:10],
        "source": "Arbeitnow",
        "description": description.strip(),
        "description_snippet": description[:300].strip(),
        "search_keyword": keyword,
    }


def fetch_jobs() -> list[dict]:
    all_raw = []
    try:
        for page in range(1, MAX_PAGES + 1):
            logger.info(f"Arbeitnow: fetching page {page}/{MAX_PAGES}")
            resp = requests.get(BASE_URL, params={"page": page}, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            results = resp.json().get("data", [])
            if not results:
                break
            all_raw.extend(results)
            logger.info(f"  {len(results)} jobs fetched")
    except requests.HTTPError as e:
        logger.error(f"Arbeitnow HTTP error: {e}")
    except Exception as e:
        logger.error(f"Arbeitnow unexpected error: {e}")

    spain_jobs = [j for j in all_raw if _is_spain_relevant(j)]

    matched = []
    for keyword in KEYWORDS:
        for job in spain_jobs:
            if _matches_keyword(job, keyword):
                matched.append(_normalize(job, keyword))

    logger.info(f"Arbeitnow: {len(matched)} jobs matched after Spain + keyword filtering")
    return matched
