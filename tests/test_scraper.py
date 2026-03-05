"""Tests for the scraper module."""

import json
from unittest.mock import patch, MagicMock

import pytest

from scraper.hackernews import HackerNewsScraper
from scraper.github_scraper import GitHubScraper
from scraper.betalist import BetaListScraper
from scraper import run_all_scrapers


# ── Hacker News ──────────────────────────────────────────────────────────────

SAMPLE_HN_RESPONSE = {
    "hits": [
        {
            "title": "Show HN: MyTool – A CLI for managing configs",
            "url": "https://mytool.dev/landing",
            "objectID": "12345",
        },
        {
            "title": "Show HN: QuickDeploy - Deploy in seconds",
            "url": "https://www.quickdeploy.io",
            "objectID": "12346",
        },
        {
            "title": "Show HN: AnotherApp",
            "url": "",
            "objectID": "12347",
        },
    ]
}


class TestHackerNewsScraper:
    """Tests for HackerNewsScraper."""

    @patch("scraper.hackernews.requests.get")
    def test_returns_list_of_dicts(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = SAMPLE_HN_RESPONSE
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = HackerNewsScraper()
        results = scraper.scrape()

        assert isinstance(results, list)
        assert len(results) == 3
        for entry in results:
            assert "name" in entry
            assert "source" in entry
            assert "source_url" in entry
            assert "current_domain" in entry

    @patch("scraper.hackernews.requests.get")
    def test_extracts_name_dash(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = SAMPLE_HN_RESPONSE
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = HackerNewsScraper()
        results = scraper.scrape()

        assert results[0]["name"] == "MyTool"
        assert results[1]["name"] == "QuickDeploy"

    @patch("scraper.hackernews.requests.get")
    def test_extracts_name_no_delimiter(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = SAMPLE_HN_RESPONSE
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = HackerNewsScraper()
        results = scraper.scrape()

        assert results[2]["name"] == "AnotherApp"

    @patch("scraper.hackernews.requests.get")
    def test_extracts_domain(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = SAMPLE_HN_RESPONSE
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = HackerNewsScraper()
        results = scraper.scrape()

        assert results[0]["current_domain"] == "mytool.dev"
        assert results[1]["current_domain"] == "quickdeploy.io"
        assert results[2]["current_domain"] is None

    @patch("scraper.hackernews.requests.get")
    def test_handles_network_error(self, mock_get):
        mock_get.side_effect = Exception("Connection refused")

        scraper = HackerNewsScraper()
        results = scraper.scrape()

        assert results == []

    def test_extract_name_static_method(self):
        assert HackerNewsScraper._extract_name("Show HN: Foo – bar") == "Foo"
        assert HackerNewsScraper._extract_name("Show HN: Foo - bar") == "Foo"
        assert HackerNewsScraper._extract_name("Show HN: Foo: bar") == "Foo"
        assert HackerNewsScraper._extract_name("Show HN: Foo") == "Foo"
        assert HackerNewsScraper._extract_name("No prefix here") == ""


# ── GitHub ───────────────────────────────────────────────────────────────────

SAMPLE_GITHUB_HTML = """
<article class="Box-row">
  <h2><a href="/acme/cool-tool">cool-tool</a></h2>
  <a href="https://cooltool.io">website</a>
</article>
<article class="Box-row">
  <h2><a href="/startup/dataflow">dataflow</a></h2>
</article>
"""


class TestGitHubScraper:
    """Tests for GitHubScraper."""

    @patch("scraper.github_scraper.requests.get")
    def test_returns_results(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.text = SAMPLE_GITHUB_HTML
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = GitHubScraper()
        results = scraper.scrape()

        assert isinstance(results, list)
        assert len(results) == 2

    @patch("scraper.github_scraper.requests.get")
    def test_extracts_name(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.text = SAMPLE_GITHUB_HTML
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = GitHubScraper()
        results = scraper.scrape()

        assert results[0]["name"] == "Cool Tool"
        assert results[1]["name"] == "Dataflow"

    @patch("scraper.github_scraper.requests.get")
    def test_handles_network_error(self, mock_get):
        mock_get.side_effect = Exception("Timeout")

        scraper = GitHubScraper()
        results = scraper.scrape()

        assert results == []


# ── BetaList ─────────────────────────────────────────────────────────────────

SAMPLE_BETALIST_HTML = """
<a class="block" href="/startups/supernova">
  <h3>Supernova</h3>
</a>
<a class="block" href="/startups/launchpad">
  <h3>Launchpad</h3>
</a>
"""


class TestBetaListScraper:
    """Tests for BetaListScraper."""

    @patch("scraper.betalist.requests.get")
    def test_returns_results(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.text = SAMPLE_BETALIST_HTML
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        scraper = BetaListScraper()
        results = scraper.scrape()

        assert isinstance(results, list)
        assert len(results) == 2
        assert results[0]["name"] == "Supernova"
        assert results[1]["name"] == "Launchpad"

    @patch("scraper.betalist.requests.get")
    def test_handles_network_error(self, mock_get):
        mock_get.side_effect = Exception("503")

        scraper = BetaListScraper()
        assert scraper.scrape() == []


# ── run_all_scrapers ─────────────────────────────────────────────────────────

class TestRunAllScrapers:
    """Tests for the aggregator function."""

    @patch.object(BetaListScraper, "scrape", return_value=[
        {"name": "Gamma", "source": "betalist", "source_url": "https://betalist.com/x",
         "current_domain": None}
    ])
    @patch.object(GitHubScraper, "scrape", return_value=[
        {"name": "Beta", "source": "github", "source_url": "https://github.com/a/b",
         "current_domain": None}
    ])
    @patch.object(HackerNewsScraper, "scrape", return_value=[
        {"name": "Alpha", "source": "hackernews",
         "source_url": "https://news.ycombinator.com/item?id=1",
         "current_domain": None}
    ])
    def test_combines_results(self, mock_hn, mock_gh, mock_bl):
        results = run_all_scrapers()
        assert len(results) == 3
        sources = {r["source"] for r in results}
        assert sources == {"hackernews", "github", "betalist"}
