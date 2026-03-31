from __future__ import annotations

from typing import Iterable, List, Set, Tuple


def classify_words(words: Iterable[str], word_ranks: dict[str, int], vocab_size: int) -> Tuple[Set[str], List[str]]:
    """Split words into known and unknown collections."""
    known_set = {w for w, rank in word_ranks.items() if rank <= vocab_size}
    unknown_list: List[str] = []
    for word in words:
        if word in known_set:
            continue
        unknown_list.append(word)
    return known_set, unknown_list

