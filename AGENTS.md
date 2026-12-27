# NameHunt: guide for AI agents

Shared rules: [kadeep47/agents-workflow](https://github.com/kadeep47/agents-workflow) `AGENTS.md` (a private rule book; if you can't open it, the rules below are enough to work here). This file adds what is specific to this repo and wins on conflicts.

## What this is
A small, signal-driven domain discovery engine in Python: it scrapes early-stage startup sources (Show HN, GitHub, BetaList and others), normalises names into domain candidates, checks availability, scores acquisition opportunities and sends alerts to Slack or Telegram.

## Layout
- `main.py`: orchestrator.
- `scraper/`, `normalizer/`, `domain_checker/`, `analyzer/`, `db/`, `notifier/`: one package per pipeline stage.
- `tests/`: pytest, one file per stage plus `test_integration.py`.
- `plan.md`, `implementation.md`: design notes.

## Commands
- Install: `python -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Test: `.venv/bin/pytest -q` (with coverage: `--cov`)
- Run: `.venv/bin/python main.py`

## Repo rules
1. Test first; run the full suite before saying done. Tests must not hit the network; mock HTTP and WHOIS at the client boundary.
2. Public repo: anyone can read it. Never commit secrets, `.env` files, personal data or employer code, and open a PR for every change; the owner reviews and merges.
3. Slack and Telegram tokens come from `.env` (git-ignored, loaded with python-dotenv); keep a `.env.example` with names only.
4. Scrape politely: respect robots.txt and site terms, rate-limit, and prefer official APIs.
5. Branch per change named `<type>/<YYYY-MM-DD>_main/<short-description>`, PR into `main`.
6. Track everything in git (shared `guides/project-memory.md`): prompts in `docs/prompts/`, decisions and rejections in `docs/decisions.md`, every change and fix in `CHANGELOG.md`. Start from the last handoff; run `bash scripts/check-tracking.sh origin/main` before finishing.

## TODO

`TODO.md` tracks this repo's feature and implementation work. Check it before starting work, and keep it current: every entry says why it is needed, when it is needed, and its timeline.
