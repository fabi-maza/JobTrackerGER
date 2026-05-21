# =============================================================================
# sources/stepstone.py — StepStone scraper (Germany's #1 job board)
# Uses requests + BeautifulSoup. Respects rate limits via random delays.
# =============================================================================

import time
import random
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
from config import KEYWORDS, LOCATIONS, SCRAPE_DELAY_MIN, SCRAPE_DELAY_MAX, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

BASE_URL = "https://www.stepstone.de/jobs"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


# _build_url construye la URL de búsqueda, _fetch_page descarga el HTML simulando un navegador real,
# _parse_jobs extrae los datos de cada tarjeta usando atributos data-at.
# fetch_jobs orquesta todo por cada combinación de keyword y ciudad.



def _build_url(keyword: str, location: str) -> str:
    # StepStone URL pattern: /jobs/{keyword}/in-{location}
    # Spaces are replaced with hyphens and special characters are URL-encoded.
    # Example: "data engineer" in "Köln" → /jobs/data-engineer/in-K%C3%B6ln
    kw = quote_plus(keyword.replace(" ", "-"))
    loc = quote_plus(location.replace(" ", "-"))
    return f"{BASE_URL}/{kw}/in-{loc}"




 # Fetches a StepStone search results page and returns it as a parsed HTML tree.
    # Before each request it waits a random 2–5 seconds — this is intentional to
    # avoid hammering the server and getting our IP blocked.
    # The HEADERS block makes the request look like a real Chrome browser visit,
    # because StepStone blocks requests that look like they're coming from a script.
    # Returns None instead of crashing if the request fails for any reason.
def _fetch_page(url: str) -> BeautifulSoup | None:
    try:
        time.sleep(random.uniform(SCRAPE_DELAY_MIN, SCRAPE_DELAY_MAX))
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "html.parser")
    except requests.HTTPError as e:
        logger.error(f"StepStone HTTP error fetching {url}: {e}")
        return None
    except Exception as e:
        logger.error(f"StepStone fetch error: {e}")
        return None




 # Extracts all job listings from a parsed StepStone HTML page.
    # Each job is rendered as an <article> tag with data-at="job-item".
    # Within each card, specific fields (title, company, location etc.) are found
    # using data-at attributes, which are more stable than CSS class names. (CSS just styling!)
    # If the primary selector finds nothing (e.g. StepStone changed their HTML),
    # a fallback tries any article tag with "job" in its class as a safety net.
    # Jobs without at least a title are skipped entirely.
def _parse_jobs(soup: BeautifulSoup, keyword: str, location: str) -> list[dict]:
    jobs = []
    # StepStone renders job cards with data-at="job-item" attribute
    cards = soup.find_all("article", attrs={"data-at": "job-item"})

    if not cards:
        # Fallback: try generic article tags with job-related classes

        cards = soup.find_all("article", class_=lambda c: c and "job" in c.lower())

    for card in cards:
        try:
            # Title
            title_tag = card.find(attrs={"data-at": "job-item-title"}) or card.find("h2")
            title = title_tag.get_text(strip=True) if title_tag else ""

            # Company
            company_tag = card.find(attrs={"data-at": "job-item-company-name"})
            company = company_tag.get_text(strip=True) if company_tag else ""

            # Location
            loc_tag = card.find(attrs={"data-at": "job-item-location"})
            job_location = loc_tag.get_text(strip=True) if loc_tag else location

            # URL
            link_tag = card.find("a", href=True)
            url = ""
            if link_tag:
                href = link_tag["href"]
                url = href if href.startswith("http") else f"https://www.stepstone.de{href}"

            # Salary (sometimes shown)
            salary_tag = card.find(attrs={"data-at": "job-item-salary"})
            salary = salary_tag.get_text(strip=True) if salary_tag else ""

            # Snippet
            snippet_tag = card.find(attrs={"data-at": "job-item-snippet"}) or card.find("p")
            snippet = snippet_tag.get_text(strip=True)[:300] if snippet_tag else ""

            if title:  # only add if we got at least a title
                jobs.append({
                    "title": title,
                    "company": company,
                    "location": job_location,
                    "salary": salary,
                    "url": url,
                    "posted_date": "",  # StepStone doesn't always expose date in card
                    "source": "StepStone",
                    "description_snippet": snippet,
                    "search_keyword": keyword,
                })
        except Exception as e:
            logger.debug(f"StepStone parse error on card: {e}")
            continue

    return jobs

 # Loops through every keyword/location
    # combination, builds the StepStone search URL, fetches and parses the page,
    # and collects all results into one list.

def fetch_jobs() -> list[dict]:
    """Scrape job listings from StepStone.de for configured keywords and locations."""
    jobs = []
    for keyword in KEYWORDS:
        for location in LOCATIONS:
            url = _build_url(keyword, location)
            logger.info(f"StepStone: scraping '{keyword}' in '{location}' → {url}")
            soup = _fetch_page(url)
            if soup:
                found = _parse_jobs(soup, keyword, location)
                jobs.extend(found)
                logger.info(f"  → {len(found)} jobs parsed")
            else:
                logger.warning(f"  → Failed to fetch page")
    return jobs
