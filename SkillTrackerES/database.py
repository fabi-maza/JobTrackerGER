# =============================================================================
# database.py — SQLite database layer
#
# All job data is stored in output/jobs.db. The database has two tables and
# one view:
#
#   jobs          — one row per unique job posting (append-only)
#   job_skills    — one row per job-skill pair (bridge / junction table)
#   skills_frequency (VIEW) — aggregated skill stats, auto-computed from
#                             job_skills so it never needs to be rebuilt
#                             manually.
#
# Power BI connection:
#   Option A — Install the SQLite ODBC driver (ch-werner.de/sqliteodbc),
#              then use "Get Data > ODBC" in Power BI Desktop.
#   Option B — In Power BI use "Get Data > Python Script" and run:
#                import sqlite3, pandas as pd
#                conn = sqlite3.connect(r"C:\...\output\jobs.db")
#                df = pd.read_sql("SELECT * FROM jobs", conn)
#              Repeat for job_skills and skills_frequency.
# =============================================================================

import os
import sqlite3
import logging

logger = logging.getLogger(__name__)

OUTPUT_DIR = "output"
DB_PATH = os.path.join(OUTPUT_DIR, "jobs.db")


def get_connection() -> sqlite3.Connection:
    """Open (or create) the SQLite database and return a connection."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    # Return rows as dict-like objects so columns are accessible by name
    conn.row_factory = sqlite3.Row
    # Enable foreign key enforcement (off by default in SQLite)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """
    Create tables and the view if they don't already exist.
    Safe to call on every run — IF NOT EXISTS makes it idempotent.
    """
    with get_connection() as conn:
        conn.executescript("""
            -- Main jobs table
            CREATE TABLE IF NOT EXISTS jobs (
                job_id          TEXT PRIMARY KEY,
                fit_score       INTEGER,
                date_added      TEXT,
                title           TEXT,
                company         TEXT,
                location        TEXT,
                salary          TEXT,
                source          TEXT,
                date_posted     TEXT,
                url             TEXT,
                search_keyword  TEXT,
                skills_count    INTEGER,
                description     TEXT
            );

            -- Bridge table linking each job to each skill found in it.
            -- The composite primary key prevents the same skill being
            -- recorded twice for the same job.
            CREATE TABLE IF NOT EXISTS job_skills (
                job_id    TEXT NOT NULL,
                skill     TEXT NOT NULL,
                category  TEXT,
                PRIMARY KEY (job_id, skill),
                FOREIGN KEY (job_id) REFERENCES jobs(job_id)
            );

            -- Aggregated skill stats — computed live from job_skills.
            -- No manual rebuild needed: query this view and it always
            -- reflects the current state of the database.
            CREATE VIEW IF NOT EXISTS skills_frequency AS
            SELECT
                skill,
                category,
                COUNT(*)                                              AS job_count,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM jobs), 1) AS pct_of_jobs
            FROM job_skills
            GROUP BY skill, category
            ORDER BY job_count DESC;
        """)
    logger.info(f"Database ready: {DB_PATH}")


def get_existing_ids() -> set[str]:
    """Return the set of job_ids already stored, used to skip duplicates."""
    with get_connection() as conn:
        rows = conn.execute("SELECT job_id FROM jobs").fetchall()
    return {row["job_id"] for row in rows}


def insert_jobs(jobs: list[dict]) -> None:
    """
    Insert a batch of new jobs and their skills into the database.

    Uses INSERT OR IGNORE so that if a job_id somehow collides (shouldn't
    happen after the get_existing_ids check, but safe to guard against),
    it is silently skipped rather than crashing.
    """
    with get_connection() as conn:
        for job in jobs:
            conn.execute(
                """
                INSERT OR IGNORE INTO jobs
                    (job_id, fit_score, date_added, title, company, location,
                     salary, source, date_posted, url, search_keyword,
                     skills_count, description)
                VALUES
                    (:job_id, :fit_score, :date_added, :title, :company, :location,
                     :salary, :source, :date_posted, :url, :search_keyword,
                     :skills_count, :description)
                """,
                job,
            )
            # Insert each skill as a separate row in job_skills
            for skill in job.get("skills_found", []):
                conn.execute(
                    """
                    INSERT OR IGNORE INTO job_skills (job_id, skill, category)
                    VALUES (?, ?, ?)
                    """,
                    (job["job_id"], skill, job["skill_categories"].get(skill, "Other")),
                )
