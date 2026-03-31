from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class RankedWord:
    word: str
    count: int
    rank: int


def rank_unknown_words(counts: Counter[str], word_ranks: dict[str, int]) -> List[RankedWord]:
    """Sort by frequency desc, then rank asc (common words first)."""
    items = [
        RankedWord(word=w, count=c, rank=word_ranks.get(w, 10**9))
        for w, c in counts.items()
    ]
    return sorted(items, key=lambda x: (-x.count, x.rank, x.word))

