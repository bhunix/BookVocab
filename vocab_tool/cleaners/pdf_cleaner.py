from __future__ import annotations

import re


def clean_pdf_text(text: str) -> str:
    """Remove common page artifacts from extracted PDF text."""
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if re.fullmatch(r"\d+", stripped):
            continue
        if stripped.lower().startswith("page ") and any(ch.isdigit() for ch in stripped):
            continue
        lines.append(stripped)
    return "\n".join(lines)

