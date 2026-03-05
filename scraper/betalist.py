"""BetaList scraper — detects newly submitted startups."""

import logging
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from scraper.base import BaseScraper

logger = logging.getLogger(__name__)

BETALIST_URL = "https://betalist.com/startups"


class BetaListScraper(BaseScraper):
    """Scrapes BetaList for recently submitted startups."""

    source_name = "betalist"

    def scrape(self) -> list[dict]:
        try:
            resp = requests.get(BETALIST_URL, timeout=15,
                                headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
        except Exception as exc:
            logger.error("BetaList scrape failed: %s", exc)
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        results = []

        for card in soup.select("a.block"):
            title_el = card.select_one("h3")
            if not title_el:
                continue

            name = title_el.get_text(strip=True)
            if not name:
                continue

            href = card.get("href", "")
            source_url = f"https://betalist.com{href}" if href.startswith("/") else href

            # BetaList doesn't always expose the startup's own domain on the listing page
            current_domain = None

            results.append({
                "name": name,
                "source": self.source_name,
                "source_url": source_url,
                "current_domain": current_domain,
            })

        return results
