# =============================================================================
# extractor.py — Skill detection in job descriptions
#
# Scans the full text of each job (title + description) for every skill
# defined in keywords.py, and attaches the list of found skills to the job.
#
# The results feed into output.py, which uses them to build:
#   - The "Skills" column in jobs_spain.csv
#   - The full skills_frequency.csv and job_skills.csv analytics files
# =============================================================================

import re
import logging
from keywords import SKILLS

logger = logging.getLogger(__name__)

# Matches any HTML tag — used to strip markup before scanning text.
# Job descriptions from Adzuna and Remotive often contain <p>, <li>, etc.
_HTML_TAG = re.compile(r"<[^>]+>")

# Pre-compile one regex pattern per skill at import time (not per job call).
# Skills are sorted longest-first so that multi-word skills like "qlik sense"
# are matched before their substrings like "qlik" — without this, "qlik sense"
# would never be found because "qlik" would match first and consume the text.
# \b is a word boundary, which prevents "r" from matching inside "reporting",
# or "go" from matching inside "golang".
_PATTERNS: dict[str, re.Pattern] = {
    skill: re.compile(r"\b" + re.escape(skill) + r"\b", re.IGNORECASE)
    for skill in sorted(SKILLS, key=len, reverse=True)
}


def _strip_html(text: str) -> str:
    """Replace HTML tags with spaces so surrounding words don't merge."""
    return _HTML_TAG.sub(" ", text)


def extract_skills(text: str) -> list[str]:
    """Return every skill from keywords.py found in the given text."""
    clean = _strip_html(text)
    return [skill for skill, pat in _PATTERNS.items() if pat.search(clean)]


def annotate_jobs(jobs: list[dict]) -> list[dict]:
    """
    Add a 'skills_found' list to each job dict.

    Combines title + full description + snippet to maximise coverage —
    some sources return a truncated snippet but also a full description field.
    """
    for job in jobs:
        text = " ".join([
            job.get("title", ""),
            job.get("description", ""),
            job.get("description_snippet", ""),
        ])
        job["skills_found"] = extract_skills(text)
    return jobs
