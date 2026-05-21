# =============================================================================
# config.py — Personalize your job search here
# =============================================================================
import os
from dotenv import load_dotenv
from profile import TARGET_TITLES
load_dotenv()
ADZUNA_APP_ID = os.environ.get("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.environ.get("ADZUNA_APP_KEY")
KEYWORDS = TARGET_TITLES  # search terms derived from your target roles




# --- Locations (used for Adzuna & StepStone scraping) ---
LOCATIONS = ["Barcelona"]

# --- Arbeitsagentur region codes (Bundesagentur für Arbeit) ---
ARBEITSAGENTUR_REGIONS = ["Barcelona"]  # e.g. ["Berlin", "Bayern"]

# --- Filters ---
EXCLUDE_KEYWORDS = ["unpaid", "internship", "praktikum", "werkstudent","senior"]
# Set to 0 to disable salary filter
MIN_SALARY_EUR = 0

# --- Output ---
OUTPUT_CSV = "jobs_germany.csv"

# --- Scraping politeness ---
SCRAPE_DELAY_MIN = 2.0  # seconds between requests
SCRAPE_DELAY_MAX = 5.0
REQUEST_TIMEOUT = 15
