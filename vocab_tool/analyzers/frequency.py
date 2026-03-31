from __future__ import annotations

from collections import Counter


def count_frequencies(words: list[str]) -> Counter[str]:
    """Count frequency of unknown words."""
    return Counter(words)

