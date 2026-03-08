"""Domain mismatch detection — compares startup's current domain vs. available alternatives."""


def detect_mismatch(current_domain: str | None, available_domains: list[dict]) -> str:
    """
    Determine the opportunity level by comparing the startup's current
    domain against what's available.

    Args:
        current_domain: The domain the startup is currently using (or None).
        available_domains: List of dicts with "domain" and "available" keys
                          (only available=True entries should be passed).

    Returns:
        One of "HIGH", "MEDIUM", "LOW", "NONE".
    """
    if not available_domains:
        return "NONE"

    available_names = {d["domain"] for d in available_domains}

    # Check if exact .com is available
    has_com = any(d.endswith(".com") for d in available_names)
    has_ai = any(d.endswith(".ai") for d in available_names)

    # If we don't know what they're using, base it on what's available
    if not current_domain:
        if has_com:
            return "HIGH"
        if has_ai:
            return "MEDIUM"
        return "LOW"

    current_tld = _extract_tld(current_domain)

    # Exact .com available but startup is NOT using a .com → HIGH
    if has_com and current_tld != ".com":
        return "HIGH"

    # They're using .dev / .io / .co while .ai is available → MEDIUM
    weak_tlds = {".dev", ".io", ".co", ".org", ".net", ".xyz"}
    if current_tld in weak_tlds and has_ai:
        return "MEDIUM"

    # Already on a strong domain (.com) → LOW
    if current_tld == ".com":
        return "LOW"

    # Fallback
    return "MEDIUM" if has_com or has_ai else "NONE"


def _extract_tld(domain: str) -> str:
    """Extract the TLD (e.g. '.com') from a domain string."""
    if not domain:
        return ""
    # Handle subdomains: "app.vectorflow.dev" → ".dev"
    parts = domain.rsplit(".", 1)
    if len(parts) == 2:
        return f".{parts[1]}"
    return ""
