"""Analyzer package — domain mismatch detection and opportunity scoring."""

from analyzer.scorer import analyze, compute_score
from analyzer.mismatch import detect_mismatch

__all__ = ["analyze", "compute_score", "detect_mismatch"]
