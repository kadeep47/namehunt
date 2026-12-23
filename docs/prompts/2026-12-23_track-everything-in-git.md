# Track everything in git

- **Date:** 2026-12-23
- **Tool and model:** Claude Code, Opus 5.6 (lead) with a Sonnet subagent
- **Branch / PR:** `docs/2026-12-23_main/track-everything-in-git` / no PR yet

## Prompts
[prompt kept private]

## Approach
Added the shared tracking templates, described the repo in `AGENTS.md`, and rebuilt history only from `git log` and files in the repo. No application code was changed.

## Outcome
Added the logs, checks, `.env.example`, the tracking rule in `AGENTS.md`, and decisions from the design notes. See `CHANGELOG.md`.

## Handoff
- **Done:** tracking files added; the three repo-check scripts run locally before commit.
- **Not done:** not pushed, no PR opened. The test suite was not run. `README.md` lists sources and domain prefixes that the code does not implement.
- **Not verified:** the CI workflow has not run on GitHub. History from before today covers only what commits and files state.
- **Next step:** review the diff, then push and open a PR.
