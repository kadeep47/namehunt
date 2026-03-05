"""Base scraper interface for all startup signal sources."""

from abc import ABC, abstractmethod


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
