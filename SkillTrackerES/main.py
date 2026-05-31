# =============================================================================
# main.py — Entry point for the Spain Skill Tracker
#
# Run this file to fetch new jobs, score them, extract skills, and write
# the three Power BI output files to the output/ folder.
#
# Usage:
#   python main.py
#
# Outputs (in output/):
#   jobs_spain.csv        — one row per job, append-only
#   skills_frequency.csv  — skill rankings across all accumulated jobs
#   job_skills.csv        — bridge table linking jobs to skills (for Power BI)
# =============================================================================

import logging
import sys
from sources import adzuna, remotive
import pipeline
import scorer
import extractor
import output

# Log to both the terminal and a file so you can review past runs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("skill_tracker.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("main")


def main():
    logger.info("=" * 60)
    logger.info("Starting Spain Skill Tracker")
    logger.info("=" * 60)

    all_jobs = []

    # --- Source 1: Adzuna ES ---
    # Searches by keyword + city using the Spanish Adzuna API endpoint.
    # Requires ADZUNA_APP_ID and ADZUNA_APP_KEY in .env (free at developer.adzuna.com).
    logger.info("[1/2] Fetching from Adzuna ES...")
    jobs = adzuna.fetch_jobs()
    logger.info(f"Adzuna: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Source 2: Remotive ---
    # Fetches remote jobs by category, then keeps only those whose title
    # matches one of our target role keywords. Fully remote jobs are valid
    # for someone based in Spain, so no location filter is applied.
    logger.info("[2/2] Fetching from Remotive...")
    jobs = remotive.fetch_jobs()
    logger.info(f"Remotive: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    logger.info(f"\nTotal raw: {len(all_jobs)}")

    # --- Pipeline ---
    # normalize → deduplicate → filter → score → extract skills
    clean_jobs = pipeline.run(all_jobs)       # clean, dedup, filter
    clean_jobs = scorer.score_jobs(clean_jobs)        # add fit_score 0-100
    clean_jobs = extractor.annotate_jobs(clean_jobs)  # add skills_found list

    logger.info(f"After pipeline: {len(clean_jobs)} jobs")

    # --- Save ---
    # Appends new jobs to jobs_spain.csv and rebuilds the two analytics files.
    written = output.save(clean_jobs)

    logger.info("=" * 60)
    logger.info(f"Done. {written} new jobs added.")
    logger.info(f"Outputs written to: {output.OUTPUT_DIR}/")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
