"""Heuristic + optional WordNet gating for tokens not in the frequency list."""
from __future__ import annotations

import functools
from typing import Optional

_VOWELS = frozenset("aeiou")
_WORDNET_WARNED = False
SHORT_WORD_WHITELIST = frozenset(
    {
        "an",
        "as",
        "at",
        "be",
        "by",
        "do",
        "go",
        "he",
        "if",
        "in",
        "is",
        "it",
        "me",
        "my",
        "no",
        "of",
        "on",
        "or",
        "so",
        "to",
        "up",
        "us",
        "we",
    }
)
SHORT_WORD_BLOCKLIST = frozenset({"foo", "op", "hdl"})


def _max_consecutive_same(s: str) -> int:
    if not s:
        return 0
    best = 1
    cur = 1
    prev = s[0]
    for ch in s[1:]:
        if ch == prev:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
            prev = ch
    return best


def is_structural_garbage(lemma: str) -> bool:
    """Likely OCR/code noise: no vowels, repeated runs, very low character diversity."""
    if not lemma.isalpha():
        return True
    if len(lemma) >= 2 and len(set(lemma)) == 1:
        return True
    if _max_consecutive_same(lemma) >= 4:
        return True
    if len(lemma) >= 4 and not any(c in _VOWELS for c in lemma):
        return True
    if len(lemma) >= 6 and len(set(lemma)) <= 2:
        return True
    return False


def _ensure_wordnet(logger: Optional[object]) -> bool:
    global _WORDNET_WARNED
    try:
        from nltk.corpus import wordnet as wn

        wn.synsets("test")
        return True
    except LookupError:
        try:
            import nltk

            nltk.download("wordnet", quiet=True)
            nltk.download("omw-1.4", quiet=True)
        except Exception:
            if logger and not _WORDNET_WARNED:
                logger.warning("WordNet data unavailable; skipping WordNet filter for unknown lemmas.")
                _WORDNET_WARNED = True
            return False
        try:
            from nltk.corpus import wordnet as wn

            wn.synsets("test")
            return True
        except Exception:
            if logger and not _WORDNET_WARNED:
                logger.warning("WordNet could not be loaded; skipping WordNet filter for unknown lemmas.")
                _WORDNET_WARNED = True
            return False


@functools.lru_cache(maxsize=50000)
def _wordnet_has_lemma(lemma: str) -> bool:
    from nltk.corpus import wordnet as wn

    return bool(wn.synsets(lemma))


def passes_wordnet_gate(lemma: str, logger: Optional[object]) -> bool:
    """Return True if lemma exists in WordNet (after ensuring corpora)."""
    if not _ensure_wordnet(logger):
        return True
    return _wordnet_has_lemma(lemma)


def should_drop_short_lemma(
    lemma: str,
    *,
    use_wordnet: bool,
    logger: Optional[object],
) -> bool:
    """Apply stricter quality gate for short lemmas (length <= 3)."""
    if len(lemma) > 3:
        return False
    if len(lemma) <= 1:
        return True
    if not lemma.isalpha():
        return True
    if lemma in SHORT_WORD_WHITELIST:
        return False
    if lemma in SHORT_WORD_BLOCKLIST:
        return True
    if not any(ch in _VOWELS for ch in lemma):
        return True
    if not use_wordnet:
        return False
    return not passes_wordnet_gate(lemma, logger)


def should_drop_unknown_lemma(
    lemma: str,
    *,
    use_wordnet: bool,
    logger: Optional[object],
) -> bool:
    """
    Drop lemmas not in word_ranks when they look like garbage or fail WordNet check.

    Caller must only invoke for lemmas *not* in word_ranks.
    """
    if is_structural_garbage(lemma):
        return True
    if not use_wordnet:
        return False
    if passes_wordnet_gate(lemma, logger):
        return False
    return True
