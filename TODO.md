# TODO

## Basic information

This file tracks what this project still needs: features to build and
implementation work to do. Every entry, in either section, must say:

- **Why** — why this is needed at all.
- **When** — when it is needed (the trigger, milestone or date that makes it due).
- **Timeline** — the expected timeline to do it once it is due.

Add new entries under the right section, keep the checkboxes honest, and move
finished entries to the bottom with the date they were done. Record the work in
the commits and in `CHANGELOG.md` where this repo has one.

## Features

Feature work: new capabilities this project should gain. One entry per feature.

<!--
### <Feature name>

- [ ] <What to build, in one or two lines.>
  - **Why:** <why this feature is needed>
  - **When:** <when it is needed — trigger, milestone or date>
  - **Timeline:** <expected timeline once due>
-->

_No feature entries yet._

## Implementation

Implementation work: building, fixing, cleaning up and improving what exists.
One entry per piece of work, each with why, when and timeline as above.

- [ ] **WHOIS lookup error handling** — stop treating failed WHOIS lookups as
  available in `domain_checker/checker.py` (currently returns
  `{"available": True}` on exception, which risks false-positive alerts).
  - **Why:** network timeouts or rate-limit errors should not generate buy
    alerts for taken domains.
  - **When:** before relying on automated alerts in regular runs.
  - **Timeline:** 1 small PR with updated unit tests.

- [ ] **Notification metadata and delivery tracking** — compute or persist
  `mismatch_level` before calling `send_notification()` in `main.py` (currently
  alerts print `Mismatch: N/A` and `Hint: Review manually.`), and only call
  `db.mark_notified()` when at least one channel succeeds.
  - **Why:** alerts lose opportunity context and failed/unconfigured runs
    permanently suppress future alerts for those startups.
  - **When:** before relying on automated Slack/Telegram alerts.
  - **Timeline:** 1 small PR with unit/integration tests.

## Completed

- [x] **Codebase cleanup, tech-debt removal and optimisation** (done
  2026-12-29) — removed unused notification SDK dependencies
  (`python-telegram-bot`, `slack-sdk`) from `requirements.txt`; extracted shared
  `extract_domain()` helper into `scraper/base.py` to remove duplication between
  `scraper/hackernews.py` and `scraper/github_scraper.py`; removed unused
  imports/variables in `scraper/betalist.py`, `scraper/hackernews.py`, and
  `tests/`; wrapped `main.py` DB usage in `try ... finally: db.close()`;
  ignored `*.db`/`*.sqlite`/`*.sqlite3` in `.gitignore`; updated `README.md`
  with `tests/` and Quick Start commands. Verified: `.venv/bin/pytest -q --cov`
  passed after uninstalling the removed dependencies (78/78 tests, 97%
  coverage); `check-branch-name.sh`, `check-large-files.sh`, and
  `check-tracking.sh origin/main` pass.
  - **Why:** every idea here has gone through multiple iterations and changes
    without a dedicated cleanup pass, so debt and misalignment accumulate.
  - **When:** before the next feature iteration on this repo, or whenever an
    agent next picks this repo up — whichever comes first.
  - **Timeline:** one focused pass; small repos in a single sitting, larger
    ones split into reviewed commits on the same branch.
