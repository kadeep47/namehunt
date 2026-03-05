"""Scraper package — aggregates all startup signal scrapers."""

import logging

from scraper.hackernews import HackerNewsScraper
from scraper.github_scraper import GitHubScraper
from scraper.betalist import BetaListScraper

logger = logging.getLogger(__name__)


def run_all_scrapers() -> list[dict]:
    """Run every registered scraper and return a combined list of results."""
    scrapers = [HackerNewsScraper(), GitHubScraper(), BetaListScraper()]
    results = []
    for scraper in scrapers:
        try:
            entries = scraper.scrape()
            logger.info("%s returned %d entries", scraper.source_name, len(entries))
            results.extend(entries)
        except Exception as exc:
            logger.error("Scraper %s crashed: %s", scraper.source_name, exc)
    return results
