from __future__ import annotations

from pathlib import Path

from vocab_tool.extractors.base import BaseExtractor


class TxtExtractor(BaseExtractor):
    """Read plain UTF-8 text files."""

    def extract(self, file_path: Path) -> str:
        return file_path.read_text(encoding="utf-8")

