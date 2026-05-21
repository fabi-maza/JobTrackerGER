# =============================================================================
# sources/arbeitsagentur.py — Bundesagentur für Arbeit (official German API)
# Free, no API key required.
# Docs: https://jobsuche.api.bund.dev/
# =============================================================================

import requests
import logging
from config import KEYWORDS, ARBEITSAGENTUR_REGIONS, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

BASE_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4/jobs"

HEADERS = {
    "User-Agent": "JobTracker/1.0 (personal use)",
    "X-API-Key": "jobboerse-jobsuche",
}

# _normalize traduce los campos en alemán de la API al formato estándar del proyecto.
# fetch_jobs itera por keyword y región, hace la llamada y normaliza cada resultado.
#Arbeitsagentur solo necesita dos funciones porque su llamada es directa y sin complejidad extra —
# en Adzuna y StepStone se separa _fetch_page porque gestiona parámetros adicionales como páginas o URLs distintas que podrían necesitarse varias veces.

# Converts a single raw Arbeitsagentur job into standard format.
# Translates field names to english
# Builds direct link, since API does not return direct link
def _normalize(raw: dict, keyword: str) -> dict:
    arbeitsort = raw.get("arbeitsort", {}) or {}
    city = arbeitsort.get("ort", "")
    region = arbeitsort.get("region", "")
    location = ", ".join(filter(None, [city, region])) or "Germany"

    ref_nr = raw.get("refnr", "")
    url = f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{ref_nr}" if ref_nr else ""

    return {
        "title": raw.get("beruf", "").strip(),
        "company": (raw.get("arbeitgeber") or "").strip(),
        "location": location,
        "salary": "",
        "url": url,
        "posted_date": (raw.get("aktuelleVeroeffentlichungsdatum") or "")[:10],
        "source": "Arbeitsagentur",
        "description_snippet": (raw.get("stellenbeschreibung") or "")[:300].strip(),
        "search_keyword": keyword,
    }

# Calls the official German federal employment agency API
def fetch_jobs() -> list[dict]:
    """Fetch jobs from Germany's official federal employment agency API."""
    jobs = []
    regions = ARBEITSAGENTUR_REGIONS if ARBEITSAGENTUR_REGIONS else [None]

    for keyword in KEYWORDS:
        for region in regions:
            try:
                label = f"'{keyword}'" + (f" in '{region}'" if region else "")
                logger.info(f"Arbeitsagentur: searching {label}")

                params = {
                    "was": keyword,
                    "angebotsart": 1,
                    "size": 100,
                    "page": 1,  # API pages start at 1, not 0
                }
                if region:
                    params["wo"] = region

                resp = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=REQUEST_TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
                results = data.get("stellenangebote") or []
                for raw in results:
                    jobs.append(_normalize(raw, keyword))
                logger.info(f"  → {len(results)} jobs found")

            except requests.HTTPError as e:
                logger.error(f"Arbeitsagentur HTTP error for '{keyword}': {e}")
            except Exception as e:
                logger.error(f"Arbeitsagentur unexpected error: {e}")
    return jobs