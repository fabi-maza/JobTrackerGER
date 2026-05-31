# =============================================================================
# profile.py — Your personal job fit profile
#
# This file drives both the search (TARGET_TITLES become search keywords)
# and the scoring (SKILLS weights determine how relevant each job is to you).
#
# Keep this updated as your skills grow — the scoring will improve over time.
# =============================================================================

# Skills you have, weighted by strength:
#   3 = core strength  (you use this daily / it's central to your CV)
#   2 = solid          (comfortable, have shipped real work with it)
#   1 = familiar       (used it, but not a selling point yet)
#
# The scorer sums the weights of matched skills and normalises to 60 points.
# Adding a new skill at weight 3 will raise the scores of jobs that mention it.
SKILLS = {
    # Core languages
    "sql": 3,
    "python": 3,

    # Core domain
    "analytics engineering": 3,
    "etl": 3,
    "elt": 3,
    "data pipeline": 3,
    "data modeling": 3,
    "data warehouse": 3,
    "kpi": 3,
    "dashboard": 3,

    # Tools & platforms
    "qlik": 3,
    "qlik sense": 3,
    "sql server": 3,
    "microsoft sql server": 3,
    "timextender": 2,
    "hubspot": 2,

    # Related skills
    "bi": 2,
    "business intelligence": 2,
    "automation": 2,
    "api integration": 2,
    "data quality": 2,
    "reporting": 2,
    "tableau": 1,
    "power bi": 1,
    "airflow": 1,
    "pandas": 1,
    "crm": 1,
}

# Job titles you are targeting.
# These are used as:
#   1. Search keywords sent to Adzuna / Remotive
#   2. A +40 point bonus when found in a job's title or description
TARGET_TITLES = [
    "analytics engineer",
    "analytics engineering",
    "business intelligence",
    "bi developer",
    "bi engineer",
    "data engineer",
    "etl developer",
    "etl engineer",
    "data analyst",
    "reporting engineer",
    "process automation",
    "python developer",
]

# Any job whose text contains one of these strings is scored 0 immediately,
# regardless of how many skills it matches. Keeps the output focused on
# roles that are actually achievable at your current experience level.
DEALBREAKERS = [
    "senior",
    "lead",
    "head of",
    "principal",
    "10+ years",
    "8+ years",
    "7+ years",
    "6+ years",
]
