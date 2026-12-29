"""Base scraper interface and shared helpers for all startup signal sources."""

from abc import ABC, abstractmethod
from urllib.parse import urlparse


def extract_domain(url: str) -> str | None:
    """Extract the hostname (without a leading 'www.') from a URL, or return None."""
    if not url:
        return None
    try:
        domain = urlparse(url).netloc
        if domain.startswith("www."):
            domain = domain[4:]
        return domain or None
    except Exception:
        return None


class BaseScraper(ABC):
    """Abstract base class that all scrapers must implement."""

    source_name: str = "unknown"

    @abstractmethod
    def scrape(self) -> list[dict]:
        """
        Scrape the source and return a list of startup entries.

        Returns:
            list[dict]: Each dict contains:
                - "name" (str): Raw startup name
                - "source" (str): Source identifier
                - "source_url" (str): Link to the original post/repo
                - "current_domain" (str | None): Domain the startup currently uses
        """
        ...
