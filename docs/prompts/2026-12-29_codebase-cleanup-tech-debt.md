# Codebase cleanup, tech-debt removal and optimisation

- **Date:** 2026-12-29
- **Tool and model:** Antigravity, Gemini Helium (Medium)
- **Branch / PR:** `chore/2026-12-28_main/codebase-cleanup-tech-debt` (PR #3)

## Prompts
[prompt kept private]

## Approach
1. Read workflow rules, `AGENTS.md`, `README.md`, `TODO.md`, `CHANGELOG.md`, `docs/decisions.md`, and all source and test files.
2. Installed dependencies in a local `.venv` (Python 3.12 via `uv`) and ran the baseline test suite (`78 passed in 2.60s`, 97% coverage).
3. Performed a behavior-preserving cleanup: removed unused dependencies (`python-telegram-bot`, `slack-sdk`), extracted duplicate `_extract_domain` logic to `scraper/base.py`, removed unused imports/variables, wrapped `main.py` DB usage in `try ... finally: db.close()`, ignored `*.db`/`*.sqlite`/`*.sqlite3` in `.gitignore`, and aligned `README.md` with actual layout and commands.
4. Recorded two non-cleanup bugs in `TODO.md` and `docs/decisions.md` instead of changing runtime behavior inside this PR.

## Outcome
- All dead imports, duplicate URL domain-extraction helpers, and unused SDK dependencies removed.
- `TODO.md`, `CHANGELOG.md`, `docs/decisions.md`, and this prompt log updated.
- Full test suite verified offline after uninstalling the removed SDK packages.

## Handoff
- **Done:** cleanup, deduplication, unused-dep removal, doc alignment, tracking updates, local tests, and repo-check scripts.
- **Not done:** PR #3 is ready for owner review and merge (not merged by agent). Two behavior bugs remain tracked in `TODO.md` (`domain_checker/checker.py` WHOIS error handling; `main.py` `mismatch_level` and `mark_notified`).
- **Not verified:** live scraping/WHOIS/Slack/Telegram calls (tests mock all external services per `AGENTS.md`).
- **Next step:** review and merge PR #3, then address the two follow-up `TODO.md` items in separate PRs.
