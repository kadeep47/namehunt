# Track everything in git

- **Date:** 2026-12-23
- **Tool and model:** Claude Code, Opus 5.6 (lead) with a Sonnet subagent
- **Branch / PR:** `docs/2026-12-23_main/track-everything-in-git`

## Prompts
[prompt kept private]

## Approach
Added the shared tracking templates, described the repo in `AGENTS.md`, and rebuilt history only from `git log` and files in the repo. No application code was changed.

## Outcome
Added the logs, checks, `.env.example`, the tracking rule in `AGENTS.md`, and decisions from the design notes. See `CHANGELOG.md`.

## Handoff
- **Done:** tracking files added; the three repo-check scripts run locally before commit.
- **Not done:** The test suite was not run. `README.md` lists sources and domain prefixes that the code does not implement.
- **Not verified:** the CI workflow has not run on GitHub. History from before today covers only what commits and files state.
- **Next step:** review and merge the PR.

## Review (2026-12-23, Claude Code, Opus 5.5)
Reviewed and merged into the agent-rules branch at the owner's request ("review this and merge this if required. and make changes like specific to the project if required").
- Fixed: `README.md` now matches the code (Indie Hackers and AngelList marked planned; prefix domains marked as left out).
- Ran the test suite (result in the PR).
- Not fixed here: a failed WHOIS lookup still counts as "available" (`domain_checker/checker.py`); that needs its own PR with a test.
- Checked: no private data in the new public files.
