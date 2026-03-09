"""Tests for the db module — uses in-memory SQLite for speed."""

from db import Database


def _make_db() -> Database:
    """Create an in-memory database for testing."""
    db = Database(db_path=":memory:")
    db.init_db()
    return db


class TestInitDb:
    def test_creates_tables(self):
        db = _make_db()
        tables = db.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = {row["name"] for row in tables}
        assert "startups" in table_names
        assert "domain_checks" in table_names
        db.close()


class TestAddStartup:
    def test_returns_id(self):
        db = _make_db()
        sid = db.add_startup("Foo", "foo", "hackernews", "https://hn.com/1")
        assert isinstance(sid, int)
        assert sid > 0
        db.close()

    def test_duplicate_returns_none(self):
        db = _make_db()
        db.add_startup("Foo", "foo", "hackernews")
        result = db.add_startup("Foo Again", "foo", "hackernews")
        assert result is None
        # Only one row should exist
        count = db.conn.execute("SELECT COUNT(*) as c FROM startups").fetchone()["c"]
        assert count == 1
        db.close()

    def test_same_name_different_source_ok(self):
        db = _make_db()
        id1 = db.add_startup("Foo", "foo", "hackernews")
        id2 = db.add_startup("Foo", "foo", "github")
        assert id1 is not None
        assert id2 is not None
        assert id1 != id2
        db.close()


class TestGetUnprocessed:
    def test_returns_unprocessed(self):
        db = _make_db()
        sid = db.add_startup("Bar", "bar", "github")
        unprocessed = db.get_unprocessed()
        assert len(unprocessed) == 1
        assert unprocessed[0]["normalized"] == "bar"
        db.close()

    def test_excludes_processed(self):
        db = _make_db()
        sid = db.add_startup("Bar", "bar", "github")
        db.add_domain_check(sid, "bar.com", True)
        unprocessed = db.get_unprocessed()
        assert len(unprocessed) == 0
        db.close()


class TestDomainCheck:
    def test_add_and_query(self):
        db = _make_db()
        sid = db.add_startup("Baz", "baz", "betalist")
        db.add_domain_check(sid, "baz.com", True)
        db.add_domain_check(sid, "baz.ai", False)
        checks = db.conn.execute(
            "SELECT * FROM domain_checks WHERE startup_id = ?", (sid,)
        ).fetchall()
        assert len(checks) == 2
        db.close()

    def test_duplicate_check_ignored(self):
        db = _make_db()
        sid = db.add_startup("Dup", "dup", "github")
        db.add_domain_check(sid, "dup.com", True)
        db.add_domain_check(sid, "dup.com", False)  # duplicate — should be ignored
        checks = db.conn.execute(
            "SELECT * FROM domain_checks WHERE startup_id = ?", (sid,)
        ).fetchall()
        assert len(checks) == 1
        db.close()


class TestScoreAndNotify:
    def test_update_and_get_high_scoring(self):
        db = _make_db()
        sid = db.add_startup("High", "high", "hackernews")
        db.add_domain_check(sid, "high.com", True)
        db.update_score(sid, 80)

        results = db.get_high_scoring(60)
        assert len(results) == 1
        assert results[0]["name"] == "High"
        assert results[0]["score"] == 80
        assert "high.com" in results[0]["available_domains"]
        db.close()

    def test_below_threshold_excluded(self):
        db = _make_db()
        sid = db.add_startup("Low", "low", "github")
        db.update_score(sid, 30)
        results = db.get_high_scoring(60)
        assert len(results) == 0
        db.close()

    def test_mark_notified(self):
        db = _make_db()
        sid = db.add_startup("Notify", "notify", "betalist")
        db.update_score(sid, 90)

        # Before notification
        assert len(db.get_high_scoring(60)) == 1

        # After notification
        db.mark_notified(sid)
        assert len(db.get_high_scoring(60)) == 0
        db.close()
