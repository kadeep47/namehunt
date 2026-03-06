"""Direct domain generator — produces name.com and name.ai only."""


def generate_domains(normalized: str) -> list[str]:
    """
    Generate direct domain candidates for a normalized startup name.

    Only produces exact-match domains (no prefix variations)
    to keep inventory low as per project strategy.

    Args:
        normalized: Cleaned, domain-friendly name string.

    Returns:
        List of domain strings, e.g. ["vectorflow.com", "vectorflow.ai"]
    """
    if not normalized:
        return []
    tlds = [".com", ".ai"]
    return [f"{normalized}{tld}" for tld in tlds]
