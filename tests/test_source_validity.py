from __future__ import annotations

"""Helpers: ensure exported vocabulary words are lemmas of tokens from the source text."""

import csv
from pathlib import Path

from vocab_tool.main import _pick_extractor
from vocab_tool.processors.tokenizer import Tokenizer


def lemmas_from_source_file(input_path: Path, forced_format: str | None) -> set[str]:
    """All lemmas produced from extracted text (same extract + tokenize path as main)."""
    extractor = _pick_extractor(input_path, forced_format)
    text = extractor.extract(input_path)
    tokenizer = Tokenizer()
    return {item.lemma for item in tokenizer.tokenize_with_case(text)}


def _words_from_vocab_export(vocabulary_path: Path) -> list[str]:
    """Read word list from .txt (one per line) or one-column .csv (optional header row)."""
    if vocabulary_path.suffix.lower() == ".csv":
        with vocabulary_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        words: list[str] = []
        for i, row in enumerate(rows):
            if not row or not row[0].strip():
                continue
            cell = row[0].strip()
            if i == 0 and cell.lower() == "word":
                continue
            words.append(cell)
        return words
    return [ln.strip() for ln in vocabulary_path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def assert_vocab_traceable_to_source(
    vocabulary_path: Path,
    input_path: Path,
    forced_format: str | None,
) -> None:
    """
    Every exported word must be the lemma of at least one alphabetic token in the
    extracted source text (no invented words).
    """
    lemmas = lemmas_from_source_file(input_path, forced_format)
    lines = _words_from_vocab_export(vocabulary_path)
    missing = [w for w in lines if w not in lemmas]
    assert not missing, f"Vocabulary contains lemmas not derived from source text: {missing}"
