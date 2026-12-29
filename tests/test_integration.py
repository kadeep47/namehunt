"""Integration test — verifies the full pipeline with mocked external services."""

from db.database import Database
from normalizer import normalize, generate_domains
from analyzer import analyze
from notifier import format_alert


class TestFullPipeline:
    """End-to-end pipeline test with mocked scrapers, WHOIS, and notifications."""

    def setup_method(self):
        """Create a fresh in-memory database for each test."""
        self.db = Database(db_path=":memory:")
        self.db.init_db()

    def teardown_method(self):
        self.db.close()

    def test_pipeline_high_scoring(self):
        """
        Full flow:
        1. Simulate 2 scraped startups
        2. Normalize names
        3. Mock WHOIS: one has .com available, one doesn't
        4. Analyze and score
        5. Verify high-scoring startup triggers notification
        """
        # -- Step 1-2: Simulate scrape + normalize + store --
        startups = [
            {"name": "VectorFlow", "source": "hackernews",
             "source_url": "https://hn.com/1", "current_domain": "vectorflow.dev"},
            {"name": "DataPipe", "source": "github",
             "source_url": "https://github.com/dp", "current_domain": "datapipe.com"},
        ]

        stored = []
        for s in startups:
            normalized = normalize(s["name"])
            sid = self.db.add_startup(
                name=s["name"], normalized=normalized,
                source=s["source"], source_url=s["source_url"],
                current_domain=s["current_domain"],
            )
            stored.append({**s, "id": sid, "normalized": normalized})

        assert len(stored) == 2

        # -- Step 3: Domain checks (mocked) --
        # VectorFlow: .com available, .ai taken
        # DataPipe: both taken (already on .com)
        mock_results = {
            "vectorflow": [
                {"domain": "vectorflow.com", "available": True},
                {"domain": "vectorflow.ai", "available": False},
            ],
            "datapipe": [
                {"domain": "datapipe.com", "available": False},
                {"domain": "datapipe.ai", "available": False},
            ],
        }

        for s in stored:
            domains = generate_domains(s["normalized"])
            results = mock_results[s["normalized"]]
            assert [r["domain"] for r in results] == domains
            for r in results:
                self.db.add_domain_check(s["id"], r["domain"], r["available"])

            # -- Step 4: Analyze --
            analysis = analyze(s, results)
            self.db.update_score(s["id"], analysis["score"])

        # -- Step 5: Verify --
        high_scoring = self.db.get_high_scoring(60)

        # VectorFlow should be high-scoring (has .com available + mismatch)
        assert len(high_scoring) == 1
        assert high_scoring[0]["name"] == "VectorFlow"
        assert high_scoring[0]["score"] >= 60
        assert "vectorflow.com" in high_scoring[0]["available_domains"]

        # DataPipe should NOT be in high-scoring
        all_names = [s["name"] for s in high_scoring]
        assert "DataPipe" not in all_names

    def test_pipeline_notification_format(self):
        """Verify notification message contains expected fields."""
        sid = self.db.add_startup("TestApp", "testapp", "betalist",
                                  current_domain="testapp.io")
        self.db.add_domain_check(sid, "testapp.com", True)
        self.db.update_score(sid, 85)

        high_scoring = self.db.get_high_scoring(60)
        assert len(high_scoring) == 1

        # Add mismatch info for formatting
        startup = high_scoring[0]
        startup["mismatch_level"] = "HIGH"

        msg = format_alert(startup)
        assert "TestApp" in msg
        assert "85/100" in msg
        assert "testapp.com" in msg

    def test_duplicate_startups_skipped(self):
        """Same startup from same source should be deduplicated."""
        id1 = self.db.add_startup("Foo", "foo", "hackernews")
        id2 = self.db.add_startup("Foo", "foo", "hackernews")

        assert id1 is not None
        assert id2 is None  # duplicate

        unprocessed = self.db.get_unprocessed()
        assert len(unprocessed) == 1

    def test_mark_notified_prevents_renotification(self):
        """After marking as notified, startup should not appear again."""
        sid = self.db.add_startup("Once", "once", "github")
        self.db.update_score(sid, 90)

        assert len(self.db.get_high_scoring(60)) == 1

        self.db.mark_notified(sid)

        assert len(self.db.get_high_scoring(60)) == 0
