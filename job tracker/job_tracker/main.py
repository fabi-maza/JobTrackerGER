
# =============================================================================
# main.py — Job tracker orchestrator

import emailer
import logging
import sys
from sources import adzuna, remotive, arbeitsagentur, stepstone, arbeitnow
import pipeline
import output
import scorer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("job_tracker.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("main")


def main():
    logger.info("=" * 60)
    logger.info("Starting Germany Job Tracker")
    logger.info("=" * 60)

    all_jobs = []

    # --- Source 1: Adzuna DE (free API, needs credentials in config.py) ---
    logger.info("\n[1/4] Fetching from Adzuna...")
    jobs = adzuna.fetch_jobs()
    logger.info(f"Adzuna: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Source 2: Remotive (free API, no key needed) ---
    logger.info("\n[2/4] Fetching from Remotive...")
    jobs = remotive.fetch_jobs()
    logger.info(f"Remotive: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Source 3: Arbeitsagentur (official German API, no key needed) ---
    logger.info("\n[3/4] Fetching from Arbeitsagentur...")
    jobs = arbeitsagentur.fetch_jobs()
    logger.info(f"Arbeitsagentur: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Source 4: StepStone (scraping) ---
    logger.info("\n[4/4] Scraping StepStone...")
    jobs = stepstone.fetch_jobs()
    logger.info(f"StepStone: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Source 5: StepStone (API) ---
    logger.info("\n[5/5] Fetching from Arbeitnow...")
    jobs = arbeitnow.fetch_jobs()
    logger.info(f"Arbeitnow: {len(jobs)} raw jobs")
    all_jobs.extend(jobs)

    # --- Pipeline ---
    logger.info(f"\nTotal raw jobs collected: {len(all_jobs)}")
    logger.info("Running deduplication and filtering pipeline...")
    clean_jobs = pipeline.run(all_jobs)
    clean_jobs = scorer.score_jobs(clean_jobs)
    logger.info(f"Jobs after pipeline: {len(clean_jobs)}")

    # --- Save ---
    logger.info(f"\nSaving to CSV...")
    written = output.save(clean_jobs)
    # --- Email ---
    emailer.send_jobs_email(output.OUTPUT_CSV, written)
    # --- Summary ---
    logger.info("\n" + "=" * 60)
    logger.info(f"Done. {written} new jobs added to '{output.OUTPUT_CSV}'")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
