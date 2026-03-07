"""Domain availability checker using WHOIS lookups."""

import logging
import os
import time

import whois

logger = logging.getLogger(__name__)

DEFAULT_RATE_LIMIT = 2  # seconds between WHOIS queries


def check_domain(domain: str) -> dict:
    """
    Check availability of a single domain via WHOIS.

    Returns:
        dict with keys "domain" (str) and "available" (bool).
    """
    try:
        w = whois.whois(domain)
        # python-whois returns None for domain_name if the domain is not registered
        if w.domain_name is None:
            return {"domain": domain, "available": True}
        return {"domain": domain, "available": False}
    except Exception as exc:
        logger.warning("WHOIS lookup for %s failed (%s) — marking as available", domain, exc)
        return {"domain": domain, "available": True}


def check_domains(domains: list[str]) -> list[dict]:
    """
    Check availability for a list of domains, with rate limiting.

    Args:
        domains: List of domain strings to check.

    Returns:
        List of dicts, each with "domain" and "available" keys.
    """
    rate_limit = float(os.getenv("WHOIS_RATE_LIMIT_SECONDS", str(DEFAULT_RATE_LIMIT)))
    results = []

    for i, domain in enumerate(domains):
        result = check_domain(domain)
        results.append(result)
        logger.info("Checked %s → %s",
                     domain, "available" if result["available"] else "taken")

        # Rate limit between checks (not after the last one)
        if i < len(domains) - 1:
            time.sleep(rate_limit)

    return results
