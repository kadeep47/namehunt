# Changelog

Newest first. Headings: Added, Changed, Fixed, Hotfix, Removed. Rejected ideas go in `docs/decisions.md`.

## 2026-12-29
### Changed
- Extracted shared `extract_domain()` helper into `scraper/base.py` and reused it in `scraper/hackernews.py` and `scraper/github_scraper.py`.
- Wrapped `main.py` database usage in `try ... finally: db.close()` so the SQLite connection is always closed on exit or error.
- Updated `tests/test_integration.py` to assert `generate_domains()` matches mocked domain results.
- Added `*.db`, `*.sqlite`, and `*.sqlite3` to `.gitignore` so local SQLite files are not committed.
- Updated `README.md` with `tests/` in the project structure and a Quick Start section matching `AGENTS.md`.
- Ticked and moved the codebase cleanup task to `## Completed` in `TODO.md`, and logged two follow-up bugs found during review (WHOIS error handling and notification `mismatch_level`/delivery tracking).

### Removed
- Unused `python-telegram-bot` and `slack-sdk` dependencies from `requirements.txt` (notifiers call the HTTP endpoints directly with `requests`).
- Unused imports and redundant code in `scraper/betalist.py`, `scraper/hackernews.py`, `tests/test_scraper.py`, `tests/test_domain_checker.py`, `tests/test_integration.py`, and `tests/test_database.py`.

## 2026-12-23
### Added
- Tracking files and checks: prompt log, decision log, changelog, `GEMINI.md`, repo-check scripts, CI workflow and PR template.
- `.env.example` listing the environment variables the code reads.

### Fixed
- CI: the branch name reaches `check-branch-name.sh` through an environment variable instead of being written into the shell command, so a crafted branch name can't run code. The check also accepts `master`, and `check-tracking.sh` is executable.
- `README.md` listed sources (Indie Hackers, AngelList) and domain prefixes that the code does not have; it now says which are planned or left out.

## 2026-12-10
### Added
- `AGENTS.md` and `CLAUDE.md` with rules for AI agents.

## 2026-03-21
### Added
- Initial commit, and `implementation.md`: build guide, testing strategy and checkpoints.

## 2026-03-11
### Added
- `main.py` orchestrator and integration tests.

## 2026-03-10
### Added
- Notifier: Telegram and Slack alerts.

## 2026-03-09
### Added
- Database module: SQLite storage with duplicate handling.

## 2026-03-08
### Added
- Analyzer: mismatch detection and scoring.

## 2026-03-07
### Added
- Domain checker: WHOIS availability checks with rate limiting.

## 2026-03-06
### Added
- Normalizer: name cleaning and domain generation.

## 2026-03-05
### Added
- Scrapers for Hacker News, GitHub and BetaList.

## 2026-03-03 to 2026-03-04
### Added
- Folder structure, project plan and README updates.
