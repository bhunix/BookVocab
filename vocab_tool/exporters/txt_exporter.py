from __future__ import annotations

from pathlib import Path
from typing import Iterable

from vocab_tool.exporters.base import BaseExporter


class TxtExporter(BaseExporter):
    """Export lines as UTF-8 plain text."""

    def export(self, words: Iterable[str], output_file: Path) -> None:
        content = "\n".join(words).strip()
        output_file.write_text(content + ("\n" if content else ""), encoding="utf-8")

