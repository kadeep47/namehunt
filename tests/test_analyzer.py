"""Tests for the analyzer module."""

from analyzer import analyze, compute_score, detect_mismatch


# ── Mismatch Detection ──────────────────────────────────────────────────────

class TestDetectMismatch:
    """Tests for detect_mismatch."""

    def test_high_com_available_using_dev(self):
        available = [{"domain": "vectorflow.com", "available": True}]
        assert detect_mismatch("vectorflow.dev", available) == "HIGH"

    def test_high_com_available_using_io(self):
        available = [{"domain": "foo.com", "available": True}]
        assert detect_mismatch("foo.io", available) == "HIGH"

    def test_medium_ai_available_using_dev(self):
        available = [{"domain": "bar.ai", "available": True}]
        assert detect_mismatch("bar.dev", available) == "MEDIUM"

    def test_low_already_on_com(self):
        available = [{"domain": "baz.ai", "available": True}]
        assert detect_mismatch("baz.com", available) == "LOW"

    def test_none_no_domains(self):
        assert detect_mismatch("foo.com", []) == "NONE"

    def test_high_no_current_domain_com_available(self):
        available = [{"domain": "xyz.com", "available": True}]
        assert detect_mismatch(None, available) == "HIGH"

    def test_medium_no_current_domain_ai_only(self):
        available = [{"domain": "xyz.ai", "available": True}]
        assert detect_mismatch(None, available) == "MEDIUM"


# ── Scoring ──────────────────────────────────────────────────────────────────

class TestComputeScore:
    """Tests for compute_score."""

    def test_high_opportunity_both_available(self):
        """Both .com and .ai available + HIGH mismatch + short name → max score."""
        available = [
            {"domain": "foo.com", "available": True},
            {"domain": "foo.ai", "available": True},
        ]
        score = compute_score("foo", available, "HIGH")
        # 35 + 25 + 25 + 15 = 100
        assert score == 100

    def test_medium_opportunity(self):
        """.ai available + MEDIUM mismatch."""
        available = [{"domain": "bar.ai", "available": True}]
        score = compute_score("barbaz", available, "MEDIUM")
        # 0 + 25 + 15 + 15 = 55
        assert score == 55

    def test_low_opportunity(self):
        """Only .ai available, LOW mismatch, long name."""
        available = [{"domain": "verylongstartupname.ai", "available": True}]
        score = compute_score("verylongstartupname", available, "LOW")
        # 0 + 25 + 5 + 5 = 35
        assert score == 35

    def test_no_domains_available(self):
        """No domains → only name simplicity points."""
        score = compute_score("tiny", [], "NONE")
        # 0 + 0 + 0 + 15 = 15
        assert score == 15

    def test_short_name_bonus(self):
        """Name ≤ 8 chars gets +15."""
        available = [{"domain": "abc.com", "available": True}]
        score = compute_score("abc", available, "NONE")
        assert score == 35 + 15  # com + simplicity

    def test_medium_name_bonus(self):
        """Name 9–12 chars gets +10."""
        available = [{"domain": "mediumname.com", "available": True}]
        score = compute_score("mediumname", available, "NONE")
        assert score == 35 + 10  # com + simplicity

    def test_long_name_bonus(self):
        """Name > 12 chars gets +5."""
        available = [{"domain": "verylongername.com", "available": True}]
        score = compute_score("verylongername", available, "NONE")
        assert score == 35 + 5

    def test_capped_at_100(self):
        """Score should never exceed 100."""
        available = [
            {"domain": "x.com", "available": True},
            {"domain": "x.ai", "available": True},
        ]
        score = compute_score("x", available, "HIGH")
        assert score <= 100


# ── Full Analysis ────────────────────────────────────────────────────────────

class TestAnalyze:
    """Tests for the analyze() orchestrator."""

    def test_high_scoring_startup(self):
        startup = {
            "id": 1,
            "normalized": "foo",
            "current_domain": "foo.dev",
        }
        domain_results = [
            {"domain": "foo.com", "available": True},
            {"domain": "foo.ai", "available": False},
        ]
        result = analyze(startup, domain_results)

        assert result["startup_id"] == 1
        assert result["mismatch_level"] == "HIGH"
        assert result["score"] >= 75
        assert "foo.com" in result["available_domains"]
        assert "foo.ai" not in result["available_domains"]

    def test_low_scoring_startup(self):
        startup = {
            "id": 2,
            "normalized": "superlongstartupname",
            "current_domain": "superlongstartupname.com",
        }
        domain_results = [
            {"domain": "superlongstartupname.com", "available": False},
            {"domain": "superlongstartupname.ai", "available": False},
        ]
        result = analyze(startup, domain_results)

        assert result["score"] < 40
        assert result["mismatch_level"] == "NONE"
        assert result["available_domains"] == []
