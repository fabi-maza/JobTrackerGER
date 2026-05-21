# =============================================================================
# scorer.py — Keyword-based job fit scorer
# Scores each job 0-100 based on match with your profile in profile.py
# =============================================================================

import logging
from profile import SKILLS, TARGET_TITLES, DEALBREAKERS

logger = logging.getLogger(__name__)


def _get_text(job: dict) -> str:
    """Combine all searchable fields into one lowercase string."""
    return " ".join([
        job.get("title", ""),
        job.get("description_snippet", ""),
        job.get("company", ""),
    ]).lower()


def score_job(job: dict) -> int:
    """
    Calculate a fit score 0-100 for a single job.

    Scoring breakdown:
    - Dealbreaker match → 0 immediately
    - Title match       → up to 40 points
    - Skill matches     → up to 60 points (weighted)
    """
    text = _get_text(job)

    # Instant zero if dealbreaker found
    for dealbreaker in DEALBREAKERS:
        if dealbreaker.lower() in text:
            return 0

    score = 0

    # Title match — up to 40 points
    for title in TARGET_TITLES:
        if title.lower() in text:
            score += 40
            break  # only count once

    # Skill matches — weighted, up to 60 points
    total_possible = sum(SKILLS.values())
    skill_score = 0
    for skill, weight in SKILLS.items():
        if skill.lower() in text:
            skill_score += weight

    # Normalize skill score to 60 point scale
    score += round((skill_score / total_possible) * 60)

    return min(score, 100)


def score_jobs(jobs: list[dict]) -> list[dict]:
    """Add a fit_score column to every job dict."""
    for job in jobs:
        job["fit_score"] = score_job(job)

    scored = sorted(jobs, key=lambda j: j["fit_score"], reverse=True)
    logger.info(f"Scoring complete. Top score: {scored[0]['fit_score'] if scored else 'N/A'}")
    return scored