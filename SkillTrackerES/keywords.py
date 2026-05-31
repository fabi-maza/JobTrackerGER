# =============================================================================
# keywords.py — Skill vocabulary for job description analysis
#
# This is the master list of skills the extractor looks for in job postings.
# Every entry here is a potential column in your Power BI skill analysis.
#
# Format: "skill name (lowercase)" → "Category"
#
# Guidelines for adding skills:
#   - Use the exact string as it appears in job postings (lowercase)
#   - Multi-word skills work fine: "machine learning", "power bi"
#   - For tools with aliases, add both: "sklearn" and "scikit-learn"
#   - The extractor uses word-boundary matching, so "r" won't match "reporting"
# =============================================================================

SKILLS = {
    # --- Programming Languages ---
    # Core languages that appear most in data/analytics job descriptions
    "python": "Programming Languages",
    "sql": "Programming Languages",
    "r": "Programming Languages",
    "scala": "Programming Languages",
    "java": "Programming Languages",
    "javascript": "Programming Languages",
    "typescript": "Programming Languages",
    "bash": "Programming Languages",
    "go": "Programming Languages",
    "rust": "Programming Languages",
    "c++": "Programming Languages",
    "c#": "Programming Languages",
    "julia": "Programming Languages",

    # --- Cloud Platforms ---
    # The big three + key managed data services
    "aws": "Cloud",
    "azure": "Cloud",
    "gcp": "Cloud",
    "google cloud": "Cloud",
    "databricks": "Cloud",
    "snowflake": "Cloud",
    "redshift": "Cloud",
    "bigquery": "Cloud",

    # --- Data Engineering ---
    # Orchestration tools, ingestion platforms, and stream processors
    "dbt": "Data Engineering",
    "airflow": "Data Engineering",
    "apache airflow": "Data Engineering",
    "spark": "Data Engineering",
    "apache spark": "Data Engineering",
    "kafka": "Data Engineering",
    "apache kafka": "Data Engineering",
    "flink": "Data Engineering",
    "prefect": "Data Engineering",
    "dagster": "Data Engineering",
    "luigi": "Data Engineering",
    "nifi": "Data Engineering",
    "glue": "Data Engineering",
    "fivetran": "Data Engineering",
    "stitch": "Data Engineering",

    # --- BI & Visualization ---
    # Tools for building dashboards and reports
    "power bi": "BI & Visualization",
    "tableau": "BI & Visualization",
    "qlik": "BI & Visualization",
    "qlik sense": "BI & Visualization",
    "looker": "BI & Visualization",
    "metabase": "BI & Visualization",
    "grafana": "BI & Visualization",
    "superset": "BI & Visualization",
    "excel": "BI & Visualization",
    "google data studio": "BI & Visualization",
    "looker studio": "BI & Visualization",

    # --- Databases ---
    # Relational, NoSQL, and analytical databases
    "postgresql": "Databases",
    "mysql": "Databases",
    "sql server": "Databases",
    "microsoft sql server": "Databases",
    "mongodb": "Databases",
    "redis": "Databases",
    "elasticsearch": "Databases",
    "clickhouse": "Databases",
    "oracle": "Databases",
    "mariadb": "Databases",
    "cassandra": "Databases",
    "dynamodb": "Databases",
    "cosmos db": "Databases",

    # --- Python Ecosystem ---
    # Libraries and frameworks commonly listed alongside Python
    "pandas": "Python Ecosystem",
    "numpy": "Python Ecosystem",
    "scikit-learn": "Python Ecosystem",
    "fastapi": "Python Ecosystem",
    "django": "Python Ecosystem",
    "flask": "Python Ecosystem",
    "pydantic": "Python Ecosystem",
    "sqlalchemy": "Python Ecosystem",

    # --- ML & AI ---
    # Machine learning frameworks and concepts
    "machine learning": "ML & AI",
    "deep learning": "ML & AI",
    "nlp": "ML & AI",
    "computer vision": "ML & AI",
    "tensorflow": "ML & AI",
    "pytorch": "ML & AI",
    "keras": "ML & AI",
    "llm": "ML & AI",
    "mlops": "ML & AI",
    "openai": "ML & AI",
    "langchain": "ML & AI",
    "hugging face": "ML & AI",

    # --- Data Concepts ---
    # Architecture patterns, methodologies, and domain vocabulary
    "etl": "Data Concepts",
    "elt": "Data Concepts",
    "data pipeline": "Data Concepts",
    "data warehouse": "Data Concepts",
    "data lake": "Data Concepts",
    "data lakehouse": "Data Concepts",
    "data modeling": "Data Concepts",
    "data quality": "Data Concepts",
    "analytics engineering": "Data Concepts",
    "data governance": "Data Concepts",
    "data mesh": "Data Concepts",
    "data catalog": "Data Concepts",
    "master data": "Data Concepts",
    "kpi": "Data Concepts",
    "dashboard": "Data Concepts",
    "reporting": "Data Concepts",
    "business intelligence": "Data Concepts",

    # --- DevOps ---
    # Infrastructure and deployment tools that often appear in data job specs
    "docker": "DevOps",
    "kubernetes": "DevOps",
    "git": "DevOps",
    "github": "DevOps",
    "gitlab": "DevOps",
    "ci/cd": "DevOps",
    "terraform": "DevOps",
    "linux": "DevOps",
    "ansible": "DevOps",
    "jenkins": "DevOps",

    # --- Process ---
    # Methodology and tooling keywords that signal team culture
    "agile": "Process",
    "scrum": "Process",
    "jira": "Process",
    "stakeholder": "Process",

    # --- Spoken Languages ---
    # Spanish companies almost always specify language requirements —
    # useful to know whether English or German fluency is expected
    "english": "Spoken Languages",
    "spanish": "Spoken Languages",
    "german": "Spoken Languages",
}
