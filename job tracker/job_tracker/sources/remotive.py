# =============================================================================
# sources/remotive.py — Remotive public API (no key needed, remote-only)
# Docs: https://remotive.com/api/remote-jobs
# Note: No location filter in API — we post-filter for Germany/remote
# =============================================================================

import requests
import logging
from config import KEYWORDS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

REMOTIVE_BASE = "https://remotive.com/api/remote-jobs"

GERMANY_SIGNALS = ["spain", "España", "Español", "es","barcelona", "bcn", "remote"]

# _is_germany_relevant filtra trabajos no relevantes para Alemania, _normalize convierte al formato estándar.
# fetch_jobs busca por keyword, aplica ambos filtros y devuelve solo los resultados relevantes.

# Remotive has no location filter in its API — it returns all remote jobs worldwide.
# This function checks whether a job is actually relevant for someone based in Germany.
# It returns True if the job is open worldwide/anywhere, or if the required location
# mentions Germany or a German city. Jobs requiring e.g. "US only" are filtered out.
def _is_germany_relevant(job: dict) -> bool:
    """Return True if the job is remote or mentions Germany."""
    candidate_region = (job.get("candidate_required_location") or "").lower()
    if not candidate_region or "worldwide" in candidate_region or "anywhere" in candidate_region:
        return True  # fully open remote
    return any(signal in candidate_region for signal in GERMANY_SIGNALS)

    # Converts a single raw Remotive job into standard format.
    # Remotive does include salary info more often than other sources
def _normalize(raw: dict, keyword: str) -> dict:
    salary = raw.get("salary", "") or ""
    return {
        "title": raw.get("title", "").strip(),
        "company": raw.get("company_name", "").strip(),
        "location": raw.get("candidate_required_location", "Remote").strip(),
        "salary": salary.strip(),
        "url": raw.get("url", "").strip(),
        "posted_date": (raw.get("publication_date") or "")[:10],
        "source": "Remotive",
        "description_snippet": raw.get("description", "")[:300].strip(),
        "search_keyword": keyword,
    }

# Searches Remotive for each keyword, then runs every result through _is_germany_relevant to drop jobs that require being based outside Germany. Returns only the relevant ones.
def fetch_jobs() -> list[dict]:
    """Fetch remote jobs from Remotive, filtered to Germany-relevant listings."""
    jobs = []
    for keyword in KEYWORDS:
        try:
            logger.info(f"Remotive: searching '{keyword}'")
            resp = requests.get(
                REMOTIVE_BASE,
                params={"search": keyword, "limit": 100},
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            results = resp.json().get("jobs", [])
            relevant = [r for r in results if _is_germany_relevant(r)]
            for raw in relevant:
                jobs.append(_normalize(raw, keyword))
            logger.info(f"  → {len(relevant)}/{len(results)} jobs relevant to Germany/remote")
        except requests.HTTPError as e:
            logger.error(f"Remotive HTTP error for '{keyword}': {e}")
        except Exception as e:
            logger.error(f"Remotive unexpected error: {e}")
    return jobs
