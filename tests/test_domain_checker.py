"""Tests for the domain_checker module."""

import time
from unittest.mock import patch, MagicMock

from domain_checker import check_domain, check_domains


class TestCheckDomain:
    """Tests for single domain check."""

    @patch("domain_checker.checker.whois.whois")
    def test_available_domain(self, mock_whois):
        """Domain with no WHOIS record should be marked available."""
        mock_whois.return_value = MagicMock(domain_name=None)
        result = check_domain("notregistered123.com")
        assert result == {"domain": "notregistered123.com", "available": True}

    @patch("domain_checker.checker.whois.whois")
    def test_taken_domain(self, mock_whois):
        """Domain with a valid WHOIS record should be marked taken."""
        mock_whois.return_value = MagicMock(domain_name="google.com")
        result = check_domain("google.com")
        assert result == {"domain": "google.com", "available": False}

    @patch("domain_checker.checker.whois.whois")
    def test_whois_exception_means_available(self, mock_whois):
        """If WHOIS throws an error, assume domain is available."""
        mock_whois.side_effect = Exception("Connection timeout")
        result = check_domain("error.com")
        assert result["available"] is True

    @patch("domain_checker.checker.whois.whois")
    def test_returns_domain_name(self, mock_whois):
        """Result dict always includes the domain name."""
        mock_whois.return_value = MagicMock(domain_name=None)
        result = check_domain("foo.ai")
        assert result["domain"] == "foo.ai"


class TestCheckDomains:
    """Tests for batch domain checking."""

    @patch("domain_checker.checker.time.sleep")
    @patch("domain_checker.checker.whois.whois")
    def test_returns_all_domains(self, mock_whois, mock_sleep):
        """All input domains should have a result."""
        mock_whois.return_value = MagicMock(domain_name=None)
        domains = ["a.com", "b.com", "c.ai", "d.ai"]
        results = check_domains(domains)
        assert len(results) == 4
        assert all(r["domain"] in domains for r in results)

    @patch("domain_checker.checker.time.sleep")
    @patch("domain_checker.checker.whois.whois")
    def test_mixed_availability(self, mock_whois, mock_sleep):
        """Some domains available, some taken."""
        def whois_side_effect(domain):
            if domain == "taken.com":
                return MagicMock(domain_name="taken.com")
            return MagicMock(domain_name=None)

        mock_whois.side_effect = whois_side_effect
        results = check_domains(["taken.com", "free.com"])
        assert results[0]["available"] is False
        assert results[1]["available"] is True

    @patch("domain_checker.checker.time.sleep")
    @patch("domain_checker.checker.whois.whois")
    def test_rate_limiting_called(self, mock_whois, mock_sleep):
        """Sleep should be called between domain checks."""
        mock_whois.return_value = MagicMock(domain_name=None)
        check_domains(["a.com", "b.com", "c.com"])
        # sleep should be called (n-1) times = 2 times
        assert mock_sleep.call_count == 2

    @patch("domain_checker.checker.time.sleep")
    @patch("domain_checker.checker.whois.whois")
    def test_single_domain_no_sleep(self, mock_whois, mock_sleep):
        """No sleep needed for a single domain."""
        mock_whois.return_value = MagicMock(domain_name=None)
        check_domains(["only.com"])
        assert mock_sleep.call_count == 0

    @patch("domain_checker.checker.time.sleep")
    @patch("domain_checker.checker.whois.whois")
    def test_empty_list(self, mock_whois, mock_sleep):
        """Empty input returns empty results."""
        results = check_domains([])
        assert results == []
        mock_whois.assert_not_called()
