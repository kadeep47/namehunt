"""NameHunt — main pipeline orchestrator.

Wires all modules together:
    Scraper → Normalizer → Domain Checker → Analyzer → (DB) → Notifier
"""

import logging
import os

from dotenv import load_dotenv

from db.database import Database
from scraper import run_all_scrapers
from normalizer import normalize, generate_domains
from domain_checker import check_domains
from analyzer import analyze
from notifier import send_notification

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("namehunt")


def main():
    """Run the full NameHunt pipeline."""
    load_dotenv()

    db = Database()
    try:
        db.init_db()
        logger.info("Pipeline started")

        # Step 1 — Scrape
        logger.info("Step 1: Scraping startup sources...")
        raw_startups = run_all_scrapers()
        logger.info("Scraped %d raw entries", len(raw_startups))

        # Step 2 — Normalize & Store
        logger.info("Step 2: Normalizing and storing...")
        new_count = 0
        for startup in raw_startups:
            normalized = normalize(startup["name"])
            if not normalized:
                continue
            result = db.add_startup(
                name=startup["name"],
                normalized=normalized,
                source=startup.get("source", "unknown"),
                source_url=startup.get("source_url"),
                current_domain=startup.get("current_domain"),
            )
            if result is not None:
                new_count += 1
        logger.info("Stored %d new startups (%d duplicates skipped)",
                    new_count, len(raw_startups) - new_count)

        # Step 3 — Domain Check
        logger.info("Step 3: Checking domain availability...")
        unprocessed = db.get_unprocessed()
        logger.info("%d startups need domain checks", len(unprocessed))

        for startup in unprocessed:
            domains = generate_domains(startup["normalized"])
            results = check_domains(domains)
            for r in results:
                db.add_domain_check(startup["id"], r["domain"], r["available"])

            # Step 4 — Analyze & Score
            analysis = analyze(startup, results)
            db.update_score(startup["id"], analysis["score"])
            logger.info("  %s → score %d (%s)",
                        startup["name"], analysis["score"], analysis["mismatch_level"])

        # Step 5 — Notify
        threshold = int(os.getenv("SCORE_THRESHOLD", "60"))
        high_scoring = db.get_high_scoring(threshold)
        logger.info("Step 5: %d startups above threshold (%d)", len(high_scoring), threshold)

        for startup in high_scoring:
            send_notification(startup)
            db.mark_notified(startup["id"])
            logger.info("  Notified: %s (score %d)", startup["name"], startup["score"])
    finally:
        db.close()

    logger.info("Pipeline complete")


if __name__ == "__main__":
    main()
