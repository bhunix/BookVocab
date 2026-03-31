from __future__ import annotations

from typing import Iterable, List, Optional, Set

import nltk
from nltk.corpus import stopwords

from vocab_tool.processors.tokenizer import TokenItem
from vocab_tool.processors.word_quality import should_drop_short_lemma, should_drop_unknown_lemma

FALLBACK_STOPWORDS = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "but",
    "in",
    "on",
    "at",
    "to",
    "of",
    "for",
    "with",
    "is",
    "are",
    "was",
    "were",
}


class WordFilter:
    """Apply filtering rules before known-word classification."""

    def __init__(
        self,
        word_ranks: dict[str, int],
        logger: Optional[object] = None,
        *,
        use_wordnet: bool = True,
    ) -> None:
        self.word_ranks = word_ranks
        self.logger = logger
        self.use_wordnet = use_wordnet
        self.stop_words = self._load_stopwords()

    def _load_stopwords(self) -> Set[str]:
        try:
            return set(stopwords.words("english"))
        except LookupError:
            try:
                nltk.download("stopwords", quiet=True)
                return set(stopwords.words("english"))
            except Exception:
                if self.logger:
                    self.logger.warning("NLTK stopwords unavailable, using fallback stopwords set.")
                return set(FALLBACK_STOPWORDS)

    def filter_tokens(self, tokens: Iterable[TokenItem]) -> List[TokenItem]:
        result: List[TokenItem] = []
        for item in tokens:
            if not item.lower.isalpha():
                continue
            if len(item.lower) == 1:
                continue
            if item.original[0].isupper() and item.lower not in self.word_ranks:
                continue
            if "." in item.original:
                continue
            if item.lower in self.stop_words:
                continue
            lemma = item.lemma
            if should_drop_short_lemma(
                lemma,
                use_wordnet=self.use_wordnet,
                logger=self.logger,
            ):
                continue
            if lemma not in self.word_ranks and should_drop_unknown_lemma(
                lemma,
                use_wordnet=self.use_wordnet,
                logger=self.logger,
            ):
                continue
            result.append(item)
        return result

