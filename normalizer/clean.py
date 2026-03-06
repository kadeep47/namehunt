"""Name-cleaning logic — converts raw startup names to domain-friendly strings."""

import re


def normalize(name: str) -> str:
    """
    Normalize a raw startup name into a clean, domain-friendly string.

    Steps:
        1. Lowercase the input.
        2. Remove all non-alphanumeric characters.
        3. Strip leading/trailing whitespace.

    Examples:
        "Vector Flow AI!" → "vectorflowai"
        "My Startup"      → "mystartup"
        "AI.Tool!"        → "aitool"
    """
    if not name:
        return ""
    cleaned = re.sub(r"[^a-z0-9]", "", name.lower())
    return cleaned
