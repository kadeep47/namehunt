# Decisions

Append-only, newest first. Features added, changed, rejected or removed, pivots and design choices. Read this before proposing a feature. To reverse a decision, add a new entry; don't edit the old one.

## 2026-12-29: Keep WHOIS error handling and notification semantics out of the cleanup PR
- **Status:** changed
- **Context:** During the codebase cleanup pass (`TODO.md`), two real behavior bugs were confirmed: `domain_checker/checker.py` treats WHOIS exceptions as `"available": True` (tested explicitly by `test_whois_exception_means_available`), and `main.py` does not pass `mismatch_level` into `send_notification()` and marks startups notified even when all channels fail or are unconfigured.
- **Decision and why:** Leave both behaviors unchanged in this behavior-preserving cleanup PR and track them as separate `TODO.md` entries. Mixing contract changes with dead-code removal makes review harder and alters existing test expectations.
- **Revisit when:** Automated alerts are turned on for regular runs.

## 2026-12-29: Remove unused notification SDK dependencies
- **Status:** removed
- **Context:** `requirements.txt` listed `python-telegram-bot>=20.0` and `slack-sdk>=3.23`, but `notifier/telegram.py` and `notifier/slack.py` call the Telegram Bot API and Slack webhook directly via `requests.post`. Neither SDK is imported anywhere in the repo or tests.
- **Decision and why:** Remove both packages from `requirements.txt` to shrink install size and avoid unused dependency maintenance. Re-add only if we adopt SDK-only features (such as async bot handlers or Socket Mode).

## 2026-03-07: Check availability with WHOIS first; a registrar API later
- **Status:** added
- **Context:** `implementation.md` (domain checker), commit `ef02984`.
- **Decision and why:** WHOIS is free and needs no key; a registrar API is faster and more accurate but needs a key and has a cost. Switch when volume grows. A failed lookup is currently treated as "available" (`domain_checker/checker.py`), so alerts can be false positives ⚠️.

## 2026-03-06: Generate exact-match `.com` and `.ai` names only
- **Status:** rejected
- **Context:** `implementation.md`, `normalizer/domains.py`, commit `97ceb6e`. The rejected option is prefix variations such as `get…` and `use…`, listed in `plan.md`.
- **Decision and why:** Keeps inventory low. (`README.md` listed the prefix variations until 2026-12-23.)

## 2026-03-03: Purchases are approved by hand
- **Status:** added
- **Context:** `plan.md`, purchase flow (date from commit history ⚠️).
- **Decision and why:** To avoid buying bad domains. The plan also rules out a large speculative inventory.
