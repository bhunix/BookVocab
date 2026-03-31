from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from word_forms.word_forms import get_word_forms

WORD_PATTERN = re.compile(r"\b[a-zA-Z]+\b")
IRREGULAR_LEMMA = {
    "better": "good",
    "best": "good",
}


@dataclass(frozen=True)
class TokenItem:
    original: str
    lower: str
    lemma: str


class Tokenizer:
    """Tokenize and lemmatize English words."""

    def tokenize_with_case(self, text: str) -> List[TokenItem]:
        tokens: List[TokenItem] = []
        for match in WORD_PATTERN.finditer(text):
            raw = match.group(0)
            lower = raw.lower()
            lemma = self._lemma(lower)
            tokens.append(TokenItem(original=raw, lower=lower, lemma=lemma))
        return tokens

    @staticmethod
    def _lemma(word: str) -> str:
        if word in IRREGULAR_LEMMA:
            return IRREGULAR_LEMMA[word]
        try:
            forms = get_word_forms(word)
            if not forms:
                return word

            all_forms = set().union(*(forms.get(key, set()) for key in ("n", "v", "a", "r")))
            if not all_forms:
                return word

            # Prefer lightweight inflection reversal to avoid jumping to unrelated derivations.
            for candidate in _candidate_base_forms(word):
                if candidate in all_forms:
                    return candidate

            # Keep the original token when available (e.g. "content"), instead of
            # selecting arbitrary alphabetic-first derivatives like "container".
            if word in all_forms:
                return word

            fallback = sorted(all_forms, key=lambda x: (len(x), x))
            if fallback:
                return fallback[0]
        except Exception:
            return word
        return word


def _candidate_base_forms(word: str) -> List[str]:
    candidates: List[str] = []
    if len(word) <= 3:
        return candidates

    if word.endswith("ies") and len(word) > 4:
        candidates.append(word[:-3] + "y")

    if word.endswith("ing") and len(word) > 5:
        base = word[:-3]
        candidates.append(base)
        candidates.append(base + "e")
        if len(base) >= 2 and base[-1] == base[-2]:
            candidates.append(base[:-1])

    if word.endswith("ed") and len(word) > 4:
        base = word[:-2]
        candidates.append(base)
        candidates.append(base + "e")
        if len(base) >= 2 and base[-1] == base[-2]:
            candidates.append(base[:-1])

    if word.endswith("es") and len(word) > 4:
        candidates.append(word[:-2])

    if word.endswith("s") and len(word) > 3:
        candidates.append(word[:-1])

    # Deduplicate while preserving generation order.
    seen = set()
    ordered: List[str] = []
    for c in candidates:
        if c and c not in seen:
            seen.add(c)
            ordered.append(c)
    return ordered

