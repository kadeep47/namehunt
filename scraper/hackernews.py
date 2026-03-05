"""Hacker News 'Show HN' scraper — detects newly launched startups."""

import logging
from urllib.parse import urlparse

import requests

from scraper.base import BaseScraper

logger = logging.getLogger(__name__)

API_URL = "https://hn.algolia.com/api/v1/search_by_date"
DEFAULT_PARAMS = {
    "query": "Show HN",
    "tags": "show_hn",
    "hitsPerPage": 30,
}


class HackerNewsScraper(BaseScraper):
    """Scrapes Hacker News 'Show HN' posts via the Algolia API."""

    source_name = "hackernews"

    def scrape(self) -> list[dict]:
        try:
            resp = requests.get(API_URL, params=DEFAULT_PARAMS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            logger.error("HackerNews scrape failed: %s", exc)
            return []

        results = []
        for hit in data.get("hits", []):
            name = self._extract_name(hit.get("title", ""))
            if not name:
                continue

            url = hit.get("url") or ""
            current_domain = self._extract_domain(url)
            source_url = f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"

            results.append({
                "name": name,
                "source": self.source_name,
                "source_url": source_url,
                "current_domain": current_domain,
            })

        return results

    @staticmethod
    def _extract_name(title: str) -> str:
        """
        Extract startup name from a Show HN title.

        Patterns handled:
            "Show HN: MyTool – A CLI for X"   → "MyTool"
            "Show HN: MyTool - A CLI for X"   → "MyTool"
            "Show HN: MyTool: A CLI for X"    → "MyTool"
            "Show HN: MyTool"                 → "MyTool"
        """
        # Remove the "Show HN:" prefix
        if ":" not in title:
            return ""
        _, _, rest = title.partition(":")
        rest = rest.strip()
        if not rest:
            return ""

        # Split on common delimiters
        for delim in ["–", " - ", ":"]:
            if delim in rest:
                name = rest.split(delim)[0].strip()
                if name:
                    return name

        return rest.strip()

    @staticmethod
    def _extract_domain(url: str) -> str | None:
        """Extract the domain from a URL, or return None."""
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
