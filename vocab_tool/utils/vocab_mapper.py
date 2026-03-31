from __future__ import annotations

from typing import Dict, List, Tuple


def resolve_vocab_size(
    vocab: int | None,
    level: str | None,
    cefr: str | None,
    mapping: Dict[str, Dict[str, int]],
) -> Tuple[int, str, List[str]]:
    """Resolve vocabulary size with priority: vocab > level > cefr."""
    notes: List[str] = []
    provided = [p for p in (vocab is not None, bool(level), bool(cefr)) if p]
    if len(provided) > 1:
        notes.append("Multiple vocab inputs provided; only highest-priority parameter is applied.")

    if vocab is not None:
        val = vocab
        source = "vocab"
    elif level:
        key = level.lower()
        if key not in mapping["exam"]:
            raise ValueError(f"Unsupported level: {level}")
        val = mapping["exam"][key]
        source = f"level:{key}"
    elif cefr:
        key = cefr.lower()
        if key not in mapping["cefr"]:
            raise ValueError(f"Unsupported CEFR: {cefr}")
        val = mapping["cefr"][key]
        source = f"cefr:{key}"
    else:
        val = 3000
        source = "default:3000"

    if val < 0:
        notes.append("Vocabulary size < 0; clamped to 0.")
        val = 0
    if val > 30000:
        notes.append("Vocabulary size > 30000; clamped to 30000.")
        val = 30000
    return val, source, notes

