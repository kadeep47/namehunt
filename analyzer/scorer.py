"""Scoring system — assigns 0–100 score to domain acquisition opportunities."""

from analyzer.mismatch import detect_mismatch


# Scoring weights
COM_AVAILABLE_POINTS = 35
AI_AVAILABLE_POINTS = 25
MISMATCH_POINTS = {"HIGH": 25, "MEDIUM": 15, "LOW": 5, "NONE": 0}
# Name simplicity thresholds
SHORT_NAME_LIMIT = 8
MEDIUM_NAME_LIMIT = 12
SHORT_NAME_POINTS = 15
MEDIUM_NAME_POINTS = 10
LONG_NAME_POINTS = 5


def compute_score(normalized_name: str, available_domains: list[dict],
                  mismatch_level: str) -> int:
    """
    Compute a 0–100 opportunity score.

    Scoring breakdown:
        - .com available:        +35
        - .ai available:         +25
        - Brand-domain mismatch: +25 (HIGH) / +15 (MEDIUM) / +5 (LOW)
        - Name simplicity:       +15 (≤8 chars) / +10 (≤12) / +5 (>12)

    Args:
        normalized_name: Cleaned startup name.
        available_domains: List of dicts with "domain" keys (only available ones).
        mismatch_level: One of "HIGH", "MEDIUM", "LOW", "NONE".

    Returns:
        Integer score, capped at 100.
    """
    score = 0
    available_names = {d["domain"] for d in available_domains}

    # .com availability
    if any(d.endswith(".com") for d in available_names):
        score += COM_AVAILABLE_POINTS

    # .ai availability
    if any(d.endswith(".ai") for d in available_names):
        score += AI_AVAILABLE_POINTS

    # Mismatch bonus
    score += MISMATCH_POINTS.get(mismatch_level, 0)

    # Name simplicity bonus
    name_len = len(normalized_name)
    if name_len <= SHORT_NAME_LIMIT:
        score += SHORT_NAME_POINTS
    elif name_len <= MEDIUM_NAME_LIMIT:
        score += MEDIUM_NAME_POINTS
    else:
        score += LONG_NAME_POINTS

    return min(score, 100)


def analyze(startup: dict, domain_results: list[dict]) -> dict:
    """
    Full analysis of a startup: mismatch detection + scoring.

    Args:
        startup: Dict with at least "id", "normalized", "current_domain".
        domain_results: List of dicts with "domain" and "available" keys.

    Returns:
        dict with "startup_id", "score", "mismatch_level", "available_domains".
    """
    available = [d for d in domain_results if d["available"]]
    mismatch = detect_mismatch(startup.get("current_domain"), available)
    score = compute_score(startup["normalized"], available, mismatch)

    return {
        "startup_id": startup["id"],
        "score": score,
        "mismatch_level": mismatch,
        "available_domains": [d["domain"] for d in available],
    }
