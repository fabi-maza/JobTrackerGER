# =============================================================================
# profile.py — Job fit profile for Fabian Mazariegos
# Based on CV: Analytics Engineer / BI Developer
# =============================================================================

# Skills and technologies — weighted by strength (1-3)
# 3 = core strength, 2 = solid experience, 1 = familiar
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

# Job titles you're targeting — any match gives a big score boost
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

# Jobs containing these score 0 immediately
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