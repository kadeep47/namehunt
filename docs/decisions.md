# Decisions

Append-only, newest first. Features added, changed, rejected or removed, pivots and design choices. Read this before proposing a feature. To reverse a decision, add a new entry; don't edit the old one.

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
