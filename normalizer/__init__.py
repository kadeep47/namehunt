"""Normalizer package — name cleaning and domain generation."""

from normalizer.clean import normalize
from normalizer.domains import generate_domains

__all__ = ["normalize", "generate_domains"]
