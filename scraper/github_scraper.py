"""GitHub scraper — detects trending repos and new organisations."""

import logging
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from scraper.base import BaseScraper

logger = logging.getLogger(__name__)

TRENDING_URL = "https://github.com/trending"


class GitHubScraper(BaseScraper):
    """Scrapes GitHub trending page for new project / org names."""

    source_name = "github"

    def scrape(self) -> list[dict]:
        try:
            resp = requests.get(TRENDING_URL, timeout=15,
                                headers={"Accept": "text/html"})
            resp.raise_for_status()
        except Exception as exc:
            logger.error("GitHub scrape failed: %s", exc)
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        results = []

        for article in soup.select("article.Box-row"):
            # Repo slug: /owner/repo
            h2 = article.select_one("h2 a")
            if not h2:
                continue

            slug = h2.get("href", "").strip("/")
            parts = slug.split("/")
            if len(parts) != 2:
                continue

            owner, repo = parts
            # Use repo name as the startup name (it's often the product name)
            name = repo.replace("-", " ").replace("_", " ").title()
            source_url = f"https://github.com/{slug}"

            # Try to get homepage domain from the repo description link
            current_domain = None
            desc_link = article.select_one("a[href^='http']")
            if desc_link:
                href = desc_link.get("href", "")
                current_domain = self._extract_domain(href)

            results.append({
                "name": name,
                "source": self.source_name,
                "source_url": source_url,
                "current_domain": current_domain,
            })

        return results

    @staticmethod
    def _extract_domain(url: str) -> str | None:
        """Extract domain from a URL."""
        if not url:
            return None
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            if domain.startswith("www."):
                domain = domain[4:]
            return domain or None
        except Exception:
            return None
