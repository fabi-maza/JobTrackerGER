# =============================================================================
# scorer.py — Job fit scoring (0–100)
#
# Scores each job against your personal profile in profile.py.
# The score is written to jobs_spain.csv and lets you sort by relevance
# in Power BI — highest score = best match for you right now.
#
# Scoring breakdown:
#   Dealbreaker found  →  score = 0 immediately (e.g. "senior", "lead")
#   Target title match →  +40 points (once, regardless of how many match)
#   Skill matches      →  up to +60 points, weighted by skill strength
#
# Total possible: 100 points
# =============================================================================

import logging
from profile import SKILLS, TARGET_TITLES, DEALBREAKERS

logger = logging.getLogger(__name__)


def _text(job: dict) -> str:
    """Combine all searchable job fields into a single lowercase string."""
    return " ".join([
        job.get("title", ""),
        job.get("description_snippet", ""),
        job.get("company", ""),
    ]).lower()


def score_job(job: dict) -> int:
    """
    Calculate a fit score for a single job.

    Dealbreakers are checked first — if any are found the function returns 0
    immediately without computing the rest, since the job is not worth applying
    to regardless of how many skills match.

    The skill score is normalised so that a perfect skill match always gives
    exactly 60 points, regardless of how many skills are in your profile.
    This makes the score stable when you add or remove skills from profile.py.
    """
    text = _text(job)

    # Instant zero if job requires experience level above your target
    for dealbreaker in DEALBREAKERS:
        if dealbreaker.lower() in text:
            return 0

    score = 0

    # Title match gives a flat +40 — counted once even if multiple titles match
    for title in TARGET_TITLES:
        if title.lower() in text:
            score += 40
            break

    # Skill score: sum of matched skill weights, normalised to a 60-point scale
    total_possible = sum(SKILLS.values())
    skill_score = sum(w for skill, w in SKILLS.items() if skill.lower() in text)
    score += round((skill_score / total_possible) * 60)

    return min(score, 100)


def score_jobs(jobs: list[dict]) -> list[dict]:
    """Score every job and return the list sorted highest-score first."""
    for job in jobs:
        job["fit_score"] = score_job(job)
    scored = sorted(jobs, key=lambda j: j["fit_score"], reverse=True)
    if scored:
        logger.info(f"Scoring complete. Top score: {scored[0]['fit_score']}")
    return scored
