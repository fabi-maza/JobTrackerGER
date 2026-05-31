# =============================================================================
# config.py — Search and filter settings
#
# Edit this file to change which cities are searched, which keywords to
# exclude, and API credentials. Profile-specific settings (your skills,
# target titles) live in profile.py instead.
# =============================================================================

import os
from dotenv import load_dotenv
from profile import TARGET_TITLES

# Load ADZUNA_APP_ID and ADZUNA_APP_KEY from the .env file
load_dotenv()

# --- Adzuna API credentials ---
# Get a free key at https://developer.adzuna.com/
# If not set, Adzuna is skipped and only Remotive runs.
ADZUNA_APP_ID = os.environ.get("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.environ.get("ADZUNA_APP_KEY")

# --- Search keywords ---
# Derived from your target titles in profile.py — these are sent as search
# queries to Adzuna and used for title-matching in Remotive.
KEYWORDS = TARGET_TITLES

# --- Locations searched on Adzuna ---
# Each keyword is searched in every location, so adding cities increases
# the number of API calls (and results). Adzuna free tier allows 250 calls/day.
LOCATIONS = ["Barcelona", "Madrid", "Valencia", "Sevilla", "remote"]

# --- Jobs to filter out ---
# Any job whose title or description contains one of these strings is dropped
# before scoring. Case-insensitive.
EXCLUDE_KEYWORDS = ["unpaid", "internship", "practicas", "becario", "beca"]

# --- Minimum salary filter ---
# Set to e.g. 30000 to drop jobs below that annual salary.
# 0 means no salary filter (most Spanish jobs don't publish salary anyway).
MIN_SALARY_EUR = 0

# --- HTTP request settings ---
SCRAPE_DELAY_MIN = 2.0   # seconds between requests (politeness)
SCRAPE_DELAY_MAX = 5.0
REQUEST_TIMEOUT = 15     # seconds before a request is abandoned
