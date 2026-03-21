# NameHunt — Implementation Guide

> **Source of truth:** [`plan.md`](file:///c:/Users/Kumar%20Akashdeep/Desktop/namehunt/plan.md)
> This document describes **how** each module is built, the data that flows between them, the dependencies required, and the tests that prove correctness.

---

## Table of Contents

1. [Project Setup](#1-project-setup)
2. [Module-wise Implementation](#2-module-wise-implementation)
   - [2.1 Database (`db/`)](#21-database-db)
   - [2.2 Scraper (`scraper/`)](#22-scraper-scraper)
   - [2.3 Normalizer (`normalizer/`)](#23-normalizer-normalizer)
   - [2.4 Domain Checker (`domain_checker/`)](#24-domain-checker-domain_checker)
   - [2.5 Analyzer (`analyzer/`)](#25-analyzer-analyzer)
   - [2.6 Notifier (`notifier/`)](#26-notifier-notifier)
   - [2.7 Orchestrator (`main.py`)](#27-orchestrator-mainpy)
3. [Data Flow](#3-data-flow)
4. [Testing Strategy](#4-testing-strategy)
5. [Development Checkpoints](#5-development-checkpoints)

---

## 1. Project Setup

### 1.1 Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ | Runtime |
| pip | latest | Package management |
| SQLite | built-in | Persistent storage |
| Git | latest | Version control |

### 1.2 Virtual Environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate
```

### 1.3 Dependencies (`requirements.txt`)

```text
# Scraping
requests>=2.31
beautifulsoup4>=4.12

# Domain checking
python-whois>=0.9

# Notifications
python-telegram-bot>=20.0   # Telegram alerts
slack-sdk>=3.23              # Slack alerts (optional)

# Testing
pytest>=7.4
pytest-cov>=4.1

# Utilities
python-dotenv>=1.0           # .env config loading
```

Install:

```bash
pip install -r requirements.txt
```

### 1.4 Environment Configuration (`.env`)

```dotenv
# Telegram
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id

# Slack (optional)
SLACK_WEBHOOK_URL=your_webhook

# Domain checker
WHOIS_RATE_LIMIT_SECONDS=2

# Scoring
SCORE_THRESHOLD=60
```

---

## 2. Module-wise Implementation

### 2.1 Database (`db/`)

**Purpose:** Central storage for all scraped startups, domain checks, and scores. Prevents duplicate processing.

#### Files

| File | Role |
|------|------|
| `db/__init__.py` | Package init; exports `Database` |
| `db/database.py` | SQLite wrapper with all CRUD operations |
| `db/schema.sql` | Optional SQL file for table definitions |

#### Schema

```sql
CREATE TABLE IF NOT EXISTS startups (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    normalized    TEXT NOT NULL,
    source        TEXT NOT NULL,           -- e.g. "hackernews", "github"
    source_url    TEXT,
    current_domain TEXT,                   -- domain the startup currently uses
    score         INTEGER DEFAULT 0,
    notified      INTEGER DEFAULT 0,       -- 0 = not sent, 1 = sent
    created_at    TEXT DEFAULT (datetime('now')),
    UNIQUE(normalized, source)
);

CREATE TABLE IF NOT EXISTS domain_checks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    startup_id    INTEGER NOT NULL,
    domain        TEXT NOT NULL,
    available     INTEGER NOT NULL,        -- 0 = taken, 1 = available
    checked_at    TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (startup_id) REFERENCES startups(id),
    UNIQUE(startup_id, domain)
);
```

#### Key Methods (`Database` class)

| Method | Signature | Description |
|--------|-----------|-------------|
| `init_db()` | `() → None` | Creates tables if they don't exist |
| `add_startup()` | `(name, normalized, source, source_url, current_domain) → int` | Insert; returns id. Skips duplicates |
| `get_unprocessed()` | `() → list[dict]` | Startups without domain checks |
| `add_domain_check()` | `(startup_id, domain, available) → None` | Store check result |
| `update_score()` | `(startup_id, score) → None` | Set computed score |
| `get_high_scoring()` | `(threshold) → list[dict]` | Startups above threshold, not yet notified |
| `mark_notified()` | `(startup_id) → None` | Flag as notified |

#### Build Steps

1. Create `db/schema.sql` with the schema above.
2. Implement `db/database.py`:
   - Constructor takes an optional `db_path` (defaults to `namehunt.db`).
   - `init_db()` reads from `schema.sql` or contains inline SQL.
   - All methods use parameterized queries to prevent SQL injection.
3. Export `Database` from `db/__init__.py`.

---

### 2.2 Scraper (`scraper/`)

**Purpose:** Fetch raw startup names and metadata from multiple signal sources.

#### Files

| File | Role |
|------|------|
| `scraper/__init__.py` | Exports `run_all_scrapers` |
| `scraper/base.py` | Abstract base class `BaseScraper` |
| `scraper/hackernews.py` | Hacker News "Show HN" scraper |
| `scraper/github_scraper.py` | GitHub trending repos/orgs |
| `scraper/betalist.py` | BetaList new startups |

> Additional scrapers (IndieHackers, AngelList, etc.) follow the same pattern and are added later.

#### Base Class

```python
# scraper/base.py
from abc import ABC, abstractmethod

class BaseScraper(ABC):
    source_name: str  # e.g. "hackernews"

    @abstractmethod
    def scrape(self) -> list[dict]:
        """
        Returns list of dicts:
        {
            "name": str,          # raw startup name
            "source_url": str,    # link to post / repo
            "current_domain": str | None
        }
        """
        ...
```

#### Hacker News Scraper — Step by Step

1. Fetch the HN Algolia API: `https://hn.algolia.com/api/v1/search_by_date?query=Show+HN&tags=show_hn`.
2. Parse the JSON; each hit has `title`, `url`, `objectID`.
3. Extract the startup name from the title (text before the first `–` or `:` delimiter).
4. If a `url` is present, extract the domain as `current_domain`.
5. Return a list of dicts matching the `BaseScraper` output format.

#### GitHub Scraper — Step by Step

1. Call the GitHub trending page or the search API for recently created repos with high stars.
2. Extract repo/org names.
3. Derive `current_domain` from the repo's homepage field (if set).

#### Orchestration

```python
# scraper/__init__.py
from scraper.hackernews import HackerNewsScraper
from scraper.github_scraper import GitHubScraper
from scraper.betalist import BetaListScraper

def run_all_scrapers() -> list[dict]:
    scrapers = [HackerNewsScraper(), GitHubScraper(), BetaListScraper()]
    results = []
    for s in scrapers:
        results.extend(s.scrape())
    return results
```

---

### 2.3 Normalizer (`normalizer/`)

**Purpose:** Convert raw startup names into clean, domain-friendly strings and generate domain variations.

#### Files

| File | Role |
|------|------|
| `normalizer/__init__.py` | Exports `normalize`, `generate_domains` |
| `normalizer/clean.py` | Name-cleaning logic |
| `normalizer/variations.py` | Domain-variation generator |

#### `normalize(name: str) → str`

Steps:
1. Lowercase the input.
2. Remove all non-alphanumeric characters (spaces, punctuation, symbols).
3. Strip leading/trailing whitespace.
4. Return the cleaned string.

Example: `"Vector Flow AI!"` → `"vectorflowai"`

#### `generate_domains(normalized: str) → list[str]`

Produces a list of candidate domains (as defined in `plan.md`):

```python
def generate_domains(normalized: str) -> list[str]:
    prefixes = ["", "get", "use", "try"]
    tlds = [".com", ".ai"]
    domains = []
    for prefix in prefixes:
        for tld in tlds:
            domains.append(f"{prefix}{normalized}{tld}")
    return domains
```

Example output for `"vectorflow"`:

```
vectorflow.com, vectorflow.ai,
getvectorflow.com, getvectorflow.ai,
usevectorflow.com, usevectorflow.ai,
tryvectorflow.com, tryvectorflow.ai
```

---

### 2.4 Domain Checker (`domain_checker/`)

**Purpose:** Query domain registrar APIs or WHOIS to determine if each candidate domain is available.

#### Files

| File | Role |
|------|------|
| `domain_checker/__init__.py` | Exports `check_domains` |
| `domain_checker/checker.py` | Availability-checking logic |

#### `check_domains(domains: list[str]) → list[dict]`

For each domain:
1. Perform a WHOIS lookup (via `python-whois`).
2. If the lookup raises an exception or returns no registrar, mark as **available**.
3. If a valid WHOIS record is returned, mark as **taken**.
4. Sleep for `WHOIS_RATE_LIMIT_SECONDS` between checks to avoid being blocked.

Return format:

```python
[
    {"domain": "vectorflow.com", "available": True},
    {"domain": "getvectorflow.com", "available": False},
    ...
]
```

#### Alternative Approach — Registrar API

| Approach | Pros | Cons |
|----------|------|------|
| **WHOIS lookup** (`python-whois`) | Free, no API key needed | Slower, rate-limited, less reliable |
| **Registrar API** (Namecheap, GoDaddy) | Fast, accurate, bulk checks | Requires API key, some cost |

**Recommendation:** Start with WHOIS for development/testing. Switch to a registrar API for production when volume increases.

---

### 2.5 Analyzer (`analyzer/`)

**Purpose:** Score each startup opportunity and detect domain mismatches.

#### Files

| File | Role |
|------|------|
| `analyzer/__init__.py` | Exports `analyze` |
| `analyzer/scorer.py` | Scoring logic (0–100) |
| `analyzer/mismatch.py` | Domain-mismatch detection |

#### Mismatch Detection (`detect_mismatch`)

```
Input: current_domain (str | None), available_domains (list[dict])
Output: opportunity_level (str) — "HIGH", "MEDIUM", "LOW", "NONE"
```

Logic (from `plan.md`):

| Condition | Level |
|-----------|-------|
| Exact `.com` available & not used by startup | HIGH |
| Using `.dev`/`.io` while `.ai` available | MEDIUM |
| Already using a strong `.com` domain | LOW |
| No available domains | NONE |

#### Scoring (`compute_score`)

```
Input: normalized_name (str), available_domains (list[dict]), mismatch_level (str)
Output: score (int, 0–100)
```

Scoring breakdown:

| Factor | Points | How |
|--------|--------|-----|
| `.com` available | +30 | Exact `name.com` in available list |
| `.ai` available | +20 | Exact `name.ai` in available list |
| Brand-domain mismatch | +25 (HIGH), +15 (MEDIUM), +5 (LOW) | From mismatch detector |
| Name simplicity | +15 | len(name) ≤ 8 → +15, ≤12 → +10, else +5 |
| Variation availability | +10 | ≥ 3 variations available |

#### `analyze(startup: dict, domain_results: list[dict]) → dict`

Combines mismatch detection and scoring:

```python
def analyze(startup: dict, domain_results: list[dict]) -> dict:
    available = [d for d in domain_results if d["available"]]
    mismatch = detect_mismatch(startup["current_domain"], available)
    score = compute_score(startup["normalized"], available, mismatch)
    return {
        "startup_id": startup["id"],
        "score": score,
        "mismatch_level": mismatch,
        "available_domains": [d["domain"] for d in available],
    }
```

---

### 2.6 Notifier (`notifier/`)

**Purpose:** Send alerts when high-scoring opportunities are found (score ≥ threshold).

#### Files

| File | Role |
|------|------|
| `notifier/__init__.py` | Exports `send_notification` |
| `notifier/telegram.py` | Telegram bot integration |
| `notifier/slack.py` | Slack webhook integration (optional) |

#### Message Format (Telegram)

```
🔥 NameHunt Alert

Startup:   VectorFlow
Current:   vectorflow.dev
Score:     85/100
Mismatch:  HIGH

Available Domains:
  • vectorflow.com ✅
  • vectorflow.ai ✅
  • getvectorflow.com ✅

💡 Hint: Exact .com available — strong acquisition target.
```

#### Build Steps

1. Create a Telegram bot via BotFather; store the token and chat ID in `.env`.
2. `notifier/telegram.py`:
   - `send_telegram(message: str) → bool` — posts to the Telegram Bot API.
   - Returns `True` on success, `False` on failure (with logged error).
3. `notifier/slack.py` (optional):
   - `send_slack(message: str) → bool` — posts to the Slack webhook URL.
4. `notifier/__init__.py`:
   - `send_notification(alert_data: dict) → None` — formats the message, calls Telegram (and optionally Slack).

---

### 2.7 Orchestrator (`main.py`)

**Purpose:** Wire all modules together in a single pipeline run.

#### Pipeline Flow

```python
# main.py
from db.database import Database
from scraper import run_all_scrapers
from normalizer import normalize, generate_domains
from domain_checker import check_domains
from analyzer import analyze
from notifier import send_notification
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    db = Database()
    db.init_db()

    # Step 1 — Scrape
    raw_startups = run_all_scrapers()

    # Step 2 — Normalize & Store
    for startup in raw_startups:
        normalized = normalize(startup["name"])
        db.add_startup(
            name=startup["name"],
            normalized=normalized,
            source=startup.get("source", "unknown"),
            source_url=startup.get("source_url"),
            current_domain=startup.get("current_domain"),
        )

    # Step 3 — Domain Check
    unprocessed = db.get_unprocessed()
    for startup in unprocessed:
        domains = generate_domains(startup["normalized"])
        results = check_domains(domains)
        for r in results:
            db.add_domain_check(startup["id"], r["domain"], r["available"])

        # Step 4 — Analyze & Score
        analysis = analyze(startup, results)
        db.update_score(startup["id"], analysis["score"])

    # Step 5 — Notify
    threshold = int(os.getenv("SCORE_THRESHOLD", "60"))
    high_scoring = db.get_high_scoring(threshold)
    for startup in high_scoring:
        send_notification(startup)
        db.mark_notified(startup["id"])

if __name__ == "__main__":
    main()
```

---

## 3. Data Flow

```
┌─────────────┐     list[dict]      ┌──────────────┐
│   Scraper    │ ──────────────────▶ │  Normalizer  │
│  (raw names) │                     │ (clean names │
└─────────────┘                     │  + domains)  │
                                     └──────┬───────┘
                                            │ list[str]
                                            ▼
                                     ┌──────────────┐
                                     │Domain Checker │
                                     │ (availability)│
                                     └──────┬───────┘
                                            │ list[dict]
                                            ▼
                     ┌──────────────┐       ┌──────────────┐
                     │   Database   │◀─────▶│   Analyzer   │
                     │   (SQLite)   │       │  (score +    │
                     └──────┬───────┘       │  mismatch)   │
                            │               └──────────────┘
                            │ high-scoring startups
                            ▼
                     ┌──────────────┐
                     │   Notifier   │
                     │ (Telegram /  │
                     │   Slack)     │
                     └──────────────┘
```

**Data Contracts:**

| From → To | Data Shape |
|-----------|-----------|
| Scraper → Normalizer | `{"name": str, "source_url": str, "current_domain": str \| None}` |
| Normalizer → Domain Checker | `list[str]` (e.g. `["vectorflow.com", "getvectorflow.com", ...]`) |
| Domain Checker → Analyzer | `[{"domain": str, "available": bool}, ...]` |
| Analyzer → Database | `{"startup_id": int, "score": int, "mismatch_level": str}` |
| Database → Notifier | `{"name": str, "current_domain": str, "score": int, "available_domains": list}` |

---

## 4. Testing Strategy

### 4.1 Test Structure

```
tests/
├── __init__.py
├── test_database.py
├── test_scraper.py
├── test_normalizer.py
├── test_domain_checker.py
├── test_analyzer.py
├── test_notifier.py
└── test_integration.py
```

Run all tests:

```bash
pytest tests/ -v --cov=.
```

---

### 4.2 Module Tests

#### `test_database.py`

| Test | Expected Outcome |
|------|-----------------|
| `test_init_creates_tables` | Tables `startups` and `domain_checks` exist after `init_db()` |
| `test_add_startup_returns_id` | Returns an integer ID > 0 |
| `test_add_duplicate_skipped` | Second insert with same `(normalized, source)` does not raise; count stays 1 |
| `test_get_unprocessed` | Returns only startups with no rows in `domain_checks` |
| `test_update_and_get_high_scoring` | After `update_score(id, 80)`, `get_high_scoring(60)` returns that startup |
| `test_mark_notified` | After marking, `get_high_scoring()` no longer returns that startup |

Use an **in-memory SQLite** database (`:memory:`) for speed.

---

#### `test_scraper.py`

| Test | Expected Outcome |
|------|-----------------|
| `test_hackernews_returns_list` | Returns a non-empty list of dicts with keys `name`, `source_url` |
| `test_hackernews_extracts_name` | Given a known title `"Show HN: MyTool – A CLI for X"`, extracted name is `"MyTool"` |
| `test_scraper_handles_network_error` | When `requests.get` raises, scraper returns `[]` without crashing |

Use **mocked HTTP responses** (`unittest.mock.patch`) — do not hit live APIs in unit tests.

---

#### `test_normalizer.py`

| Test | Input | Expected Output |
|------|-------|-----------------|
| `test_lowercase` | `"VectorFlow"` | `"vectorflow"` |
| `test_remove_spaces` | `"My Startup"` | `"mystartup"` |
| `test_remove_symbols` | `"AI.Tool!"` | `"aitool"` |
| `test_empty_string` | `""` | `""` |
| `test_generate_domains_count` | `"xyz"` | 8 domains (4 prefixes × 2 TLDs) |
| `test_generate_domains_format` | `"abc"` | Contains `"abc.com"`, `"getabc.ai"`, etc. |

---

#### `test_domain_checker.py`

| Test | Expected Outcome |
|------|-----------------|
| `test_available_domain` | Mock WHOIS to raise exception → returns `{"available": True}` |
| `test_taken_domain` | Mock WHOIS to return valid record → returns `{"available": False}` |
| `test_rate_limiting` | With 3 domains, total time ≥ `2 × RATE_LIMIT` seconds |
| `test_returns_all_domains` | Input list of 4 domains → output list has 4 results |

---

#### `test_analyzer.py`

| Test | Scenario | Expected Score Range |
|------|----------|---------------------|
| `test_high_opportunity` | `.com` available, startup uses `.dev` | ≥ 75 |
| `test_medium_opportunity` | `.ai` available, `.com` taken | 40–74 |
| `test_low_opportunity` | Good `.com` already in use | < 40 |
| `test_mismatch_high` | `.com` available, not used | Returns `"HIGH"` |
| `test_mismatch_none` | No domains available | Returns `"NONE"` |
| `test_short_name_bonus` | Name ≤ 8 chars gets +15 | Score includes simplicity bonus |

---

#### `test_notifier.py`

| Test | Expected Outcome |
|------|-----------------|
| `test_telegram_message_sent` | Mock API call succeeds → returns `True` |
| `test_telegram_failure_handled` | Mock API returns error → returns `False`, no crash |
| `test_message_format` | Output message contains startup name, score, and available domains |

---

### 4.3 Integration Test (`test_integration.py`)

**Purpose:** Verify the full pipeline from scraping to notification with mocked external services.

```python
def test_full_pipeline():
    """
    1. Mock scrapers to return 2 known startups.
    2. Normalize names and generate domains.
    3. Mock WHOIS to mark some domains available.
    4. Run analyzer — verify scores are computed.
    5. Mock notifier — verify high-scoring startup triggers alert.
    6. Verify database state is consistent.
    """
```

Expected outcomes:
- Database contains 2 startups with domain checks.
- Startup with `.com` available has score ≥ threshold.
- Notification was sent for the high-scoring startup only.
- Low-scoring startup is **not** notified.

---

## 5. Development Checkpoints

Each checkpoint is a natural pause point to verify quality before moving on.

| # | Checkpoint | Modules Covered | Validation |
|---|-----------|----------------|------------|
| 1 | **Database layer works** | `db/` | `pytest tests/test_database.py` passes; tables are created, CRUD works |
| 2 | **Scraper fetches data** | `scraper/` | `pytest tests/test_scraper.py` passes; mocked responses return expected dicts |
| 3 | **Normalizer cleans names** | `normalizer/` | `pytest tests/test_normalizer.py` passes; edge cases handled |
| 4 | **Domain checker queries** | `domain_checker/` | `pytest tests/test_domain_checker.py` passes; rate limiting verified |
| 5 | **Analyzer scores correctly** | `analyzer/` | `pytest tests/test_analyzer.py` passes; scoring matches rules from plan.md |
| 6 | **Notifier sends alerts** | `notifier/` | `pytest tests/test_notifier.py` passes; message format correct |
| 7 | **Pipeline runs end-to-end** | `main.py` + all | `pytest tests/test_integration.py` passes; full flow with mocks |
| 8 | **Manual smoke test** | all | Run `python main.py` manually; verify SQLite DB is populated, Telegram alert received |

---

## Recommended Build Order

Build modules in dependency order (bottom-up):

```
1. db/          ← no dependencies, everything depends on it
2. normalizer/  ← pure functions, no I/O
3. scraper/     ← depends on normalizer for name extraction patterns
4. domain_checker/ ← depends on normalizer for domain list
5. analyzer/    ← depends on domain_checker results
6. notifier/    ← depends on analyzer output
7. main.py      ← wires everything together
```

After each module: write tests → run tests → commit.
