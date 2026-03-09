"""SQLite database wrapper for NameHunt — stores startups, domain checks, and scores."""

import os
import sqlite3
import logging

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = "namehunt.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS startups (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    normalized    TEXT NOT NULL,
    source        TEXT NOT NULL,
    source_url    TEXT,
    current_domain TEXT,
    score         INTEGER DEFAULT 0,
    notified      INTEGER DEFAULT 0,
    created_at    TEXT DEFAULT (datetime('now')),
    UNIQUE(normalized, source)
);

CREATE TABLE IF NOT EXISTS domain_checks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    startup_id    INTEGER NOT NULL,
    domain        TEXT NOT NULL,
    available     INTEGER NOT NULL,
    checked_at    TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (startup_id) REFERENCES startups(id),
    UNIQUE(startup_id, domain)
);
"""


class Database:
    """Lightweight SQLite wrapper for all NameHunt data operations."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or os.getenv("NAMEHUNT_DB_PATH", DEFAULT_DB_PATH)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def init_db(self) -> None:
        """Create tables if they don't exist."""
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()
        logger.info("Database initialized at %s", self.db_path)

    def add_startup(self, name: str, normalized: str, source: str,
                    source_url: str | None = None,
                    current_domain: str | None = None) -> int | None:
        """
        Insert a startup. Skips duplicates (same normalized + source).

        Returns:
            The row ID on success, or None if duplicate.
        """
        try:
            cursor = self.conn.execute(
                """INSERT INTO startups (name, normalized, source, source_url, current_domain)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, normalized, source, source_url, current_domain),
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Duplicate — (normalized, source) already exists
            return None

    def get_unprocessed(self) -> list[dict]:
        """
        Return startups that have no entries in domain_checks yet.
        """
        rows = self.conn.execute(
            """SELECT s.* FROM startups s
               LEFT JOIN domain_checks dc ON s.id = dc.startup_id
               WHERE dc.id IS NULL"""
        ).fetchall()
        return [dict(row) for row in rows]

    def add_domain_check(self, startup_id: int, domain: str, available: bool) -> None:
        """Store a domain availability check result."""
        try:
            self.conn.execute(
                """INSERT INTO domain_checks (startup_id, domain, available)
                   VALUES (?, ?, ?)""",
                (startup_id, domain, int(available)),
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            # Duplicate check — already recorded
            pass

    def update_score(self, startup_id: int, score: int) -> None:
        """Set the computed score for a startup."""
        self.conn.execute(
            "UPDATE startups SET score = ? WHERE id = ?",
            (score, startup_id),
        )
        self.conn.commit()

    def get_high_scoring(self, threshold: int = 60) -> list[dict]:
        """
        Return startups with score >= threshold that haven't been notified.
        Includes their available domains.
        """
        rows = self.conn.execute(
            """SELECT s.*,
                      GROUP_CONCAT(dc.domain) as available_domains_csv
               FROM startups s
               LEFT JOIN domain_checks dc ON s.id = dc.startup_id AND dc.available = 1
               WHERE s.score >= ? AND s.notified = 0
               GROUP BY s.id""",
            (threshold,),
        ).fetchall()

        results = []
        for row in rows:
            d = dict(row)
            csv = d.pop("available_domains_csv", None)
            d["available_domains"] = csv.split(",") if csv else []
            results.append(d)
        return results

    def mark_notified(self, startup_id: int) -> None:
        """Flag a startup as notified so it won't be returned again."""
        self.conn.execute(
            "UPDATE startups SET notified = 1 WHERE id = ?",
            (startup_id,),
        )
        self.conn.commit()

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()
